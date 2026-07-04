# 🎯 E-Commerce Website with Sentiment Analysis

A full-featured Python e-commerce application with product listings, customer reviews, and **automatic sentiment analysis** using AI (positive/negative/neutral classification).

## ✨ Features

### 📦 Product Management
- Display products with pricing and stock information
- Multiple product categories (Electronics, Accessories)
- Product filtering and search functionality
- Product detail pages with full information

### 📝 Review System
- Add customer reviews with 5-star ratings
- View all reviews for each product
- Customer names and timestamps
- Real-time review updates

### 🎯 Sentiment Analysis (AI-Powered)
- **Automatic sentiment classification** of reviews
- Three sentiment categories:
  - ✅ **Positive** (😊) - Happy, satisfied customers
  - ❌ **Negative** (😞) - Unhappy, dissatisfied customers
  - ➖ **Neutral** (😐) - Unbiased, objective feedback
- Sentiment confidence scores (-1 to +1)
- **Visual sentiment badges** on reviews
- **Statistics dashboard** showing sentiment breakdown
- Overall sentiment statistics across all products

### 🎨 User Interface
- Modern, responsive Bootstrap design
- Real-time product and review updates
- Interactive modal forms for adding reviews
- **Color-coded sentiment badges** (Green/Red/Gray)
- Statistics cards showing sentiment breakdown
- Mobile-friendly responsive layout

## 🛠️ Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLite with SQLAlchemy ORM
- **Sentiment Analysis**: TextBlob (Natural Language Processing)
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript (ES6)
- **API**: RESTful API with JSON responses

## 📋 Installation & Setup

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Step 1: Clone the Repository
```bash
git clone https://github.com/kgrguru36-create/Sentimental-analysis.git
cd Sentimental-analysis
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python app.py
```

### Step 5: Access the Application
Open your browser and navigate to:
```
http://localhost:5000
```

## 📊 Database

The application automatically initializes with dummy data:

### 6 Sample Products
- Wireless Headphones ($79.99) - Electronics
- Smart Watch ($199.99) - Electronics
- USB-C Cable ($12.99) - Accessories
- Laptop Stand ($39.99) - Accessories
- Portable Speaker ($59.99) - Electronics
- Phone Case ($19.99) - Accessories

### 20+ Sample Reviews
With mixed sentiments:
- **Positive Reviews**: "Excellent!", "Amazing!", "Worth every penny!"
- **Negative Reviews**: "Terrible", "Disappointed", "Waste of money"
- **Neutral Reviews**: "It works", "Nothing special"

## 🔌 API Endpoints

### Products
```
GET  /api/products                    # Get all products
GET  /api/products?category=Electronics  # Filter by category
GET  /api/products/<id>              # Get product details with reviews
POST /api/products                    # Create new product
```

### Reviews & Sentiment
```
POST /api/reviews                     # Add review (auto sentiment analysis)
GET  /api/products/<id>/reviews       # Get reviews for product
GET  /api/sentiment-stats             # Get overall sentiment statistics
```

## 📁 File Structure

```
Sentimental-analysis/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── README.md                   # Documentation
├── .gitignore                  # Git ignore file
└── templates/
    ├── base.html              # Base HTML template
    ├── index.html             # Product listing page
    └── product_detail.html    # Product detail page
```

## 🧠 Sentiment Analysis Explained

### How It Works
The application uses **TextBlob** library for NLP sentiment analysis:

1. **Polarity Scoring**: Each review text is analyzed and given a polarity score (-1 to +1)
2. **Classification**: Score is classified into three categories:
   - **Positive**: Polarity > 0.1
   - **Negative**: Polarity < -0.1
   - **Neutral**: Polarity between -0.1 and 0.1

### Examples
```
✅ "Excellent quality! Highly recommend!" → Positive (0.8)
❌ "Terrible product. Stopped working." → Negative (-0.7)
➖ "It works okay. Nothing special." → Neutral (0.0)
```

## 🎯 Key Features Demo

### Homepage
- View all products in a grid layout
- See **sentiment statistics dashboard**:
  - Total reviews count
  - Positive reviews (Green) 😊
  - Negative reviews (Red) 😞
  - Neutral reviews (Gray) 😐
- Search and filter products by category
- Add reviews for any product

### Product Detail Page
- View complete product information
- See all customer reviews
- View **sentiment analysis** for each review:
  - Color-coded badges (Green/Red/Gray)
  - Star ratings
  - Customer names and dates
- View **sentiment breakdown** statistics
- Add your own review

### Review Submission
- Enter customer name
- Select 5-star rating
- Write detailed review
- **Sentiment automatically analyzed** upon submission

## 🔧 Customization

### Add More Products
Edit `app.py` and modify the `products_data` list in `init_db()` function:

```python
products_data = [
    {
        'name': 'Your Product',
        'description': 'Product description',
        'price': 99.99,
        'stock': 100,
        'image_url': 'https://...',
        'category': 'Your Category'
    }
]
```

### Modify Sentiment Thresholds
Edit the `analyze_sentiment()` function in `app.py`:

```python
def analyze_sentiment(text):
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    if polarity > 0.1:      # Adjust threshold
        sentiment = 'positive'
    elif polarity < -0.1:   # Adjust threshold
        sentiment = 'negative'
    else:
        sentiment = 'neutral'
    
    return sentiment, round(polarity, 3)
```

### Change Styling
Modify CSS in `templates/base.html` to customize colors and appearance.

## 🚀 Features Overview

| Feature | Status | Details |
|---------|--------|----------|
| Product Listing | ✅ | Display 6 sample products |
| Product Details | ✅ | Full product information |
| Review System | ✅ | 5-star ratings with comments |
| Sentiment Analysis | ✅ | AI-powered classification |
| Statistics | ✅ | Dashboard with sentiment breakdown |
| Search | ✅ | Product search functionality |
| Filtering | ✅ | Filter by category |
| Responsive Design | ✅ | Mobile-friendly UI |

## 📈 Future Enhancements

- [ ] User authentication and profiles
- [ ] Shopping cart and checkout system
- [ ] Order history and tracking
- [ ] Advanced ML-based sentiment analysis
- [ ] Email notifications
- [ ] Product recommendations
- [ ] Admin panel
- [ ] Review moderation system
- [ ] Sentiment graphs and charts

## 🐛 Troubleshooting

### Port already in use
```bash
python app.py --port 5001
```

### Database errors
```bash
rm ecommerce.db  # Delete database and restart
python app.py
```

### Module not found
```bash
pip install -r requirements.txt
```

## 📄 License

This project is open source and available for educational purposes.

## 💬 Support

For issues or questions, please create an issue in the GitHub repository.

---

**Happy Shopping! 🛍️**

*Built with ❤️ using Python, Flask, and AI*
