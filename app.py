from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DB_PATH = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Schema includes category and description columns
    conn.execute('''
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            ingredients TEXT NOT NULL,
            instructions TEXT NOT NULL
        )
    ''')
    
    # Pre-populate with diverse recipes to showcase data retrieval
    cursor = conn.execute('SELECT COUNT(*) FROM recipes')
    if cursor.fetchone()[0] == 0:
        pre_recipes = [
            ("Authentic Spaghetti Carbonara", "Dinner", "The classic Roman pasta dish made with silky eggs, pecorino cheese, and crispy guanciale.", 
             "200g spaghetti, 150g guanciale, 3 egg yolks, 40g Pecorino Romano, Black pepper", 
             "1. Crisp guanciale in a pan. 2. Whisk yolks and cheese. 3. Cook pasta al dente. 4. Toss pasta with fat, remove from heat, and stir in egg mixture."),
            ("Chicken Tikka Masala", "Dinner", "Tender grilled chicken pieces in a rich, spiced tomato and cream sauce.", 
             "1kg chicken, 2 cups tomato puree, 1 cup heavy cream, Spices (Garam masala, Cumin, Turmeric)", 
             "1. Marinate and grill chicken. 2. Sauté onions and spices. 3. Add tomatoes and simmer. 4. Stir in cream and chicken."),
            ("Classic Caesar Salad", "Lunch", "Crisp romaine lettuce tossed in a savory, garlicky dressing with parmesan.", 
             "1 head Romaine lettuce, 1/2 cup Croutons, Parmesan, Caesar dressing", 
             "1. Whisk dressing. 2. Toss lettuce with dressing. 3. Top with parmesan and croutons."),
            ("Avocado Toast", "Breakfast", "Creamy avocado and crunchy sourdough for a quick, healthy meal.", 
             "2 slices Sourdough, 1 Avocado, Chili flakes, Lemon, Salt", 
             "1. Toast bread. 2. Mash avocado with lemon. 3. Spread and top with chili."),
            ("Mango Smoothie", "Snack", "A tropical, refreshing blend of ripe mango and creamy yogurt.", 
             "1 Mango, 1/2 cup Greek Yogurt, 1/2 cup Milk", 
             "1. Blend all ingredients until smooth. 2. Serve chilled.")
        ]
        conn.executemany('INSERT INTO recipes (title, category, description, ingredients, instructions) VALUES (?, ?, ?, ?, ?)', pre_recipes)
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    # Demonstrates dynamic data retrieval from SQL
    conn = get_db_connection()
    recipes = conn.execute('SELECT * FROM recipes ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('index.html', recipes=recipes)

@app.route('/recipe/<int:id>')
def recipe_detail(id):
    # Dynamic routing for specific content delivery
    conn = get_db_connection()
    recipe = conn.execute('SELECT * FROM recipes WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('detail.html', recipe=recipe)

@app.route('/submit', methods=('GET', 'POST'))
def submit():
    if request.method == 'POST':
        # Error Catching: .get() ensures the app doesn't crash if a field is missing
        title = request.form.get('title')
        category = request.form.get('category')
        description = request.form.get('description')
        ingredients = request.form.get('ingredients')
        instructions = request.form.get('instructions')

        if not all([title, category, description, ingredients, instructions]):
            return "Error: All fields are required", 400

        conn = get_db_connection()
        conn.execute('INSERT INTO recipes (title, category, description, ingredients, instructions) VALUES (?, ?, ?, ?, ?)',
                     (title, category, description, ingredients, instructions))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('submit.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)