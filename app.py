from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
from textblob import TextBlob
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
CORS(app)

# ==================== DATABASE MODELS ====================

class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(500))
    category = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviews = db.relationship('Review', backref='product', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'stock': self.stock,
            'image_url': self.image_url,
            'category': self.category,
            'rating': self.get_average_rating(),
            'review_count': len(self.reviews)
        }
    
    def get_average_rating(self):
        if not self.reviews:
            return 0
        total = sum(review.rating for review in self.reviews)
        return round(total / len(self.reviews), 2)


class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    customer_name = db.Column(db.String(255), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text, nullable=False)
    sentiment = db.Column(db.String(20))  # positive, negative, neutral
    sentiment_score = db.Column(db.Float)  # -1 to 1
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'customer_name': self.customer_name,
            'rating': self.rating,
            'comment': self.comment,
            'sentiment': self.sentiment,
            'sentiment_score': self.sentiment_score,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }


# ==================== HELPER FUNCTIONS ====================

def analyze_sentiment(text):
    """Analyze sentiment of review text using TextBlob"""
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    if polarity > 0.1:
        sentiment = 'positive'
    elif polarity < -0.1:
        sentiment = 'negative'
    else:
        sentiment = 'neutral'
    
    return sentiment, round(polarity, 3)


# ==================== ROUTES ====================

# ===== PRODUCTS =====
@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products with optional filtering"""
    category = request.args.get('category')
    
    if category:
        products = Product.query.filter_by(category=category).all()
    else:
        products = Product.query.all()
    
    return jsonify([product.to_dict() for product in products])


@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a single product by ID"""
    product = Product.query.get_or_404(product_id)
    product_data = product.to_dict()
    
    # Get sentiment statistics
    reviews = Review.query.filter_by(product_id=product_id).all()
    sentiment_stats = {
        'positive': len([r for r in reviews if r.sentiment == 'positive']),
        'negative': len([r for r in reviews if r.sentiment == 'negative']),
        'neutral': len([r for r in reviews if r.sentiment == 'neutral'])
    }
    
    product_data['sentiment_stats'] = sentiment_stats
    product_data['reviews'] = [review.to_dict() for review in reviews]
    
    return jsonify(product_data)


@app.route('/api/products', methods=['POST'])
def create_product():
    """Create a new product"""
    data = request.get_json()
    
    product = Product(
        name=data.get('name'),
        description=data.get('description'),
        price=data.get('price'),
        stock=data.get('stock', 0),
        image_url=data.get('image_url'),
        category=data.get('category')
    )
    
    db.session.add(product)
    db.session.commit()
    
    return jsonify(product.to_dict()), 201


# ===== REVIEWS =====
@app.route('/api/reviews', methods=['POST'])
def create_review():
    """Create a new review for a product"""
    data = request.get_json()
    
    product = Product.query.get_or_404(data.get('product_id'))
    
    # Analyze sentiment
    sentiment, sentiment_score = analyze_sentiment(data.get('comment', ''))
    
    review = Review(
        product_id=data.get('product_id'),
        customer_name=data.get('customer_name'),
        rating=data.get('rating'),
        comment=data.get('comment'),
        sentiment=sentiment,
        sentiment_score=sentiment_score
    )
    
    db.session.add(review)
    db.session.commit()
    
    return jsonify(review.to_dict()), 201


@app.route('/api/products/<int:product_id>/reviews', methods=['GET'])
def get_product_reviews(product_id):
    """Get all reviews for a product"""
    product = Product.query.get_or_404(product_id)
    reviews = Review.query.filter_by(product_id=product_id).all()
    
    sentiment_breakdown = {
        'positive': len([r for r in reviews if r.sentiment == 'positive']),
        'negative': len([r for r in reviews if r.sentiment == 'negative']),
        'neutral': len([r for r in reviews if r.sentiment == 'neutral'])
    }
    
    return jsonify({
        'product': product.to_dict(),
        'sentiment_breakdown': sentiment_breakdown,
        'reviews': [review.to_dict() for review in reviews]
    })


@app.route('/api/sentiment-stats', methods=['GET'])
def get_sentiment_stats():
    """Get sentiment statistics across all products"""
    reviews = Review.query.all()
    
    stats = {
        'total_reviews': len(reviews),
        'positive': len([r for r in reviews if r.sentiment == 'positive']),
        'negative': len([r for r in reviews if r.sentiment == 'negative']),
        'neutral': len([r for r in reviews if r.sentiment == 'neutral']),
        'average_rating': round(sum(r.rating for r in reviews) / len(reviews), 2) if reviews else 0
    }
    
    return jsonify(stats)


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Render product detail page"""
    return render_template('product_detail.html', product_id=product_id)


# ==================== DATABASE INITIALIZATION ====================

def init_db():
    """Initialize database with dummy data"""
    with app.app_context():
        db.create_all()
        
        # Check if data already exists
        if Product.query.first():
            return
        
        # Dummy products
        products_data = [
            {
                'name': 'Wireless Headphones',
                'description': 'High-quality wireless headphones with noise cancellation',
                'price': 79.99,
                'stock': 50,
                'image_url': 'https://via.placeholder.com/300?text=Wireless+Headphones',
                'category': 'Electronics'
            },
            {
                'name': 'Smart Watch',
                'description': 'Feature-rich smartwatch with health tracking',
                'price': 199.99,
                'stock': 35,
                'image_url': 'https://via.placeholder.com/300?text=Smart+Watch',
                'category': 'Electronics'
            },
            {
                'name': 'USB-C Cable',
                'description': 'Durable USB-C charging cable',
                'price': 12.99,
                'stock': 200,
                'image_url': 'https://via.placeholder.com/300?text=USB-C+Cable',
                'category': 'Accessories'
            },
            {
                'name': 'Laptop Stand',
                'description': 'Adjustable aluminum laptop stand',
                'price': 39.99,
                'stock': 75,
                'image_url': 'https://via.placeholder.com/300?text=Laptop+Stand',
                'category': 'Accessories'
            },
            {
                'name': 'Portable Speaker',
                'description': 'Waterproof portable Bluetooth speaker',
                'price': 59.99,
                'stock': 60,
                'image_url': 'https://via.placeholder.com/300?text=Portable+Speaker',
                'category': 'Electronics'
            },
            {
                'name': 'Phone Case',
                'description': 'Protective phone case with shock absorption',
                'price': 19.99,
                'stock': 150,
                'image_url': 'https://via.placeholder.com/300?text=Phone+Case',
                'category': 'Accessories'
            }
        ]
        
        # Dummy reviews for each product
        reviews_data = [
            # Wireless Headphones reviews
            {
                'product_idx': 0,
                'customer_name': 'John Smith',
                'rating': 5,
                'comment': 'Excellent quality! The sound is amazing and the noise cancellation works perfectly. Highly recommend!'
            },
            {
                'product_idx': 0,
                'customer_name': 'Sarah Johnson',
                'rating': 4,
                'comment': 'Good headphones, comfortable to wear for long periods. Battery life is decent.'
            },
            {
                'product_idx': 0,
                'customer_name': 'Mike Davis',
                'rating': 2,
                'comment': 'Disappointed with the build quality. Started having connectivity issues after a month.'
            },
            {
                'product_idx': 0,
                'customer_name': 'Emma Wilson',
                'rating': 5,
                'comment': 'Worth every penny! The sound quality is outstanding and they look great too.'
            },
            # Smart Watch reviews
            {
                'product_idx': 1,
                'customer_name': 'Alex Turner',
                'rating': 5,
                'comment': 'Amazing smartwatch! Tracks all my workouts perfectly and the battery lasts all day.'
            },
            {
                'product_idx': 1,
                'customer_name': 'Lisa Chen',
                'rating': 3,
                'comment': 'It works okay but the app could be better. Interface is a bit confusing.'
            },
            {
                'product_idx': 1,
                'customer_name': 'James Brown',
                'rating': 1,
                'comment': 'Terrible product. Stopped working after two weeks. Waste of money!'
            },
            {
                'product_idx': 1,
                'customer_name': 'Rachel Green',
                'rating': 4,
                'comment': 'Good value for the price. Health tracking is accurate and design is sleek.'
            },
            # USB-C Cable reviews
            {
                'product_idx': 2,
                'customer_name': 'Tom Harris',
                'rating': 5,
                'comment': 'Perfect cable! Charges fast and very durable. Excellent quality.'
            },
            {
                'product_idx': 2,
                'customer_name': 'Nina Patel',
                'rating': 3,
                'comment': 'Cable works fine but nothing special. Regular USB-C cable.'
            },
            {
                'product_idx': 2,
                'customer_name': 'Bob Johnson',
                'rating': 2,
                'comment': 'Cable stopped working after a few months. Poor quality.'
            },
            # Laptop Stand reviews
            {
                'product_idx': 3,
                'customer_name': 'Carol White',
                'rating': 5,
                'comment': 'Fantastic stand! Very sturdy and easy to adjust. My neck feels so much better!'
            },
            {
                'product_idx': 3,
                'customer_name': 'David Martinez',
                'rating': 4,
                'comment': 'Good product. A bit expensive but it is quality. Would recommend.'
            },
            {
                'product_idx': 3,
                'customer_name': 'Anna Schmidt',
                'rating': 2,
                'comment': 'Not as good as expected. Feels wobbly sometimes.'
            },
            # Portable Speaker reviews
            {
                'product_idx': 4,
                'customer_name': 'Kevin Lee',
                'rating': 5,
                'comment': 'Love this speaker! Great sound and waterproof. Perfect for outdoor activities.'
            },
            {
                'product_idx': 4,
                'customer_name': 'Sophie Baker',
                'rating': 4,
                'comment': 'Good speaker overall. Sound quality is decent and battery life is good.'
            },
            {
                'product_idx': 4,
                'customer_name': 'Paul Anderson',
                'rating': 2,
                'comment': 'Disappointed. Sound quality is not as advertised. Waste of money.'
            },
            # Phone Case reviews
            {
                'product_idx': 5,
                'customer_name': 'Jessica Taylor',
                'rating': 5,
                'comment': 'Excellent case! Very protective and looks amazing. Highly satisfied!'
            },
            {
                'product_idx': 5,
                'customer_name': 'Mark Thompson',
                'rating': 3,
                'comment': 'Case does its job. Adequate protection but design could be better.'
            },
            {
                'product_idx': 5,
                'customer_name': 'Lauren Garcia',
                'rating': 4,
                'comment': 'Great case! Good quality and protection. Happy with my purchase.'
            }
        ]
        
        # Add products to database
        products = []
        for product_data in products_data:
            product = Product(**product_data)
            products.append(product)
            db.session.add(product)
        
        db.session.commit()
        
        # Add reviews to database
        for review_data in reviews_data:
            product_idx = review_data.pop('product_idx')
            product_id = products[product_idx].id
            
            # Analyze sentiment
            sentiment, sentiment_score = analyze_sentiment(review_data['comment'])
            
            review = Review(
                product_id=product_id,
                customer_name=review_data['customer_name'],
                rating=review_data['rating'],
                comment=review_data['comment'],
                sentiment=sentiment,
                sentiment_score=sentiment_score
            )
            db.session.add(review)
        
        db.session.commit()
        print("Database initialized with dummy data!")


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
