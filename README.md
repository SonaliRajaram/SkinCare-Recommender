## Skincare Product Recommender using NLP
An intelligent recommendation system that helps users find personalized skincare products based on their skin type, concerns, and preferences using Natural Language Processing (NLP) and Machine Learning techniques.

## Features

- **Personalized Recommendations** - Provides tailored product suggestions based on user input
- **Smart Search** - Uses NLP to understand product descriptions and ingredients
- **Multi-Factor Matching** - Considers skin type, concerns, ingredients, budget and more
- **Product Information** - Detailed product data including ingredients, benefits, and prices
- **Interactive UI** - User-friendly web interface for inputting preferences and viewing recommendations
- **Scalable Backend** - FastAPI-based API service with efficient data processing

## Project Structure

```
SkinCare_Recommender_NLP/
├── backend/                 # FastAPI backend service
│   ├── core/               # Core backend functionality
│   ├── routes/             # API route definitions  
│   ├── schemas/           # Data models and schemas
│   ├── services/         # Business logic and services
│   └── main.py           # FastAPI application entry point
│
├── data/                   # Dataset files
│   ├── processed/         # Cleaned and processed data
│   └── raw/              # Original dataset files
│
├── frontend/              # Web interface
│   ├── static/           # CSS, JS and static assets
│   └── templates/        # HTML templates
│
├── models/               # Trained model files
│   ├── fm_model.pt       # Factorization Machine model
│   ├── sbert_embeddings.npy  # SBERT embeddings
│   └── products_meta.csv    # Product metadata
│
├── notebooks/            # Jupyter notebooks
│   ├── FM_Model.ipynb    # FM model training
│   └── SBERT_Model.ipynb # SBERT model training
│
└── requirements.txt      # Python dependencies
```

## Installation

### 1. Clone the repository
```sh
git clone https://github.com/yourusername/SkinCare_Recommender_NLP.git
cd SkinCare_Recommender_NLP
```

### 2. Set up Python environment
```sh
python -m venv env
source env/bin/activate  # On Windows use: env\Scripts\activate
pip install -r requirements.txt
```

### 3. Download pre-trained models
```sh
# Download SBERT model
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

## Usage

### Start the backend server:
```sh
cd backend
uvicorn main:app --reload
```

### Open the web interface:
Open `http://localhost:8000` in your browser to access the recommendation interface.

## Model Details

### Factorization Machine (FM)
- Trained on product-skin type interactions
- Considers multiple feature interactions
- Optimized for personalized recommendations

### Sentence-BERT
- Used for ingredient and description understanding
- Based on all-MiniLM-L6-v2 model
- Generates 384-dimensional embeddings

## API Documentation

The backend provides the following key endpoints:

- `POST /api/recommend` - Get product recommendations
- `GET /api/products` - List all products
- `GET /api/products/{id}` - Get product details

Full API documentation available at: `http://localhost:8000/docs`

## Development

### Running Tests
```sh
pytest backend/tests/
```

### Training Models
```sh
jupyter notebook notebooks/
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- SBERT implementation based on [sentence-transformers](https://www.sbert.net/)
- Product data sourced from publicly available cosmetics datasets
- Frontend template inspired by modern web design practices
