# Food Delivery Delay Prediction System (MVC)

A complete Streamlit MVC system based on the uploaded **food delivery study** and the provided **Foodpanda-inspired dataset**.

## What this system includes
- Complete SQLite database initialization
- Dataset import into a relational database
- Random Forest + Logistic Regression model training and comparison
- Dashboard with business KPIs and charts
- Prediction page using the trained model
- Prediction history with search, edit, delete, and CSV export
- Database schema SQL file
- MVC folder structure ready for VS Code

## Important note about the study vs dataset
The study mentions operational features like **delivery distance**, **preparation time**, and **driver availability**.
The uploaded CSV does **not** contain those columns. To keep the system accurate and runnable, this project is based on the **actual dataset fields that exist** and uses defensible engineered features from the available date/order columns.

## Project structure
- `app.py` - main Streamlit app
- `controllers/` - app logic
- `models/` - database and ML layer
- `views/` - UI pages
- `utils/` - styling helpers
- `data/food_delivery_dataset.csv` - dataset copy
- `schema.sql` - database schema

## Run in VS Code
1. Open the project folder in VS Code
2. Create a virtual environment
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the app:
   ```bash
   streamlit run app.py
   ```

## Default database
The app creates `food_delivery_system.db` automatically on first run.
