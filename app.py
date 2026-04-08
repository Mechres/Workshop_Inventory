import os
import pandas as pd
from io import BytesIO
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
from models import db, Item
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'dev-key-workshop-inventory'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

db.init_app(app)

# Create database and uploads folder if they don't exist
with app.app_context():
    # Simple migration: check if room column exists, if not, add it
    # Since we are in dev/local and it's a new project, we can also just delete the db if it fails
    # but let's try a safe approach
    try:
        db.create_all()
        # Check if room exists by trying to query it
        Item.query.with_entities(Item.room).first()
    except Exception:
        print("Database schema mismatch. Attempting to add 'room' column...")
        from sqlalchemy import text
        with db.engine.connect() as conn:
            try:
                conn.execute(text("ALTER TABLE item ADD COLUMN room VARCHAR(50) DEFAULT 'Workshop'"))
                conn.commit()
                print("Added 'room' column successfully.")
            except Exception as e:
                print(f"Could not add column (it might already exist): {e}")

# ... existing routes ...

@app.route('/export')
def export_excel():
    items = Item.query.all()
    data = []
    for item in items:
        data.append({
            'Name': item.name,
            'Category': item.category,
            'Quantity': item.quantity,
            'Room': item.room,
            'Location': item.location,
            'Manufacturer': item.manufacturer,
            'Package Type': item.package_type,
            'Datasheet URL': item.datasheet_url,
            'Notes': item.specs_notes
        })
    
    df = pd.DataFrame(data)
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Inventory')
    
    output.seek(0)
    return send_file(output, 
                     download_name=f"inventory_{datetime.now().strftime('%Y%m%d')}.xlsx",
                     as_attachment=True)

@app.route('/import', methods=['POST'])
def import_excel():
    if 'excel_file' not in request.files:
        flash('No file part')
        return redirect(url_for('index'))
    
    file = request.files['excel_file']
    if file.filename == '':
        flash('No selected file')
        return redirect(url_for('index'))
        
    if file:
        try:
            df = pd.read_excel(file)
            count = 0
            for _, row in df.iterrows():
                # Mapping Excel columns to model fields
                new_item = Item(
                    name=str(row.get('Name', '')),
                    category=str(row.get('Category', 'General')),
                    quantity=int(row.get('Quantity', 0)),
                    room=str(row.get('Room', 'Workshop')),
                    location=str(row.get('Location', 'Unknown')),
                    manufacturer=str(row.get('Manufacturer', '')) if pd.notna(row.get('Manufacturer')) else None,
                    package_type=str(row.get('Package Type', '')) if pd.notna(row.get('Package Type')) else None,
                    datasheet_url=str(row.get('Datasheet URL', '')) if pd.notna(row.get('Datasheet URL')) else None,
                    specs_notes=str(row.get('Notes', '')) if pd.notna(row.get('Notes')) else None
                )
                db.session.add(new_item)
                count += 1
            
            db.session.commit()
            flash(f'Successfully imported {count} items!')
        except Exception as e:
            db.session.rollback()
            flash(f'Error importing file: {e}')
            
    return redirect(url_for('index'))

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    query = request.args.get('q', '')
    category_filter = request.args.get('category', '')
    room_filter = request.args.get('room', '')
    
    items_query = Item.query
    
    if query:
        items_query = items_query.filter(
            (Item.name.ilike(f'%{query}%')) | 
            (Item.location.ilike(f'%{query}%')) |
            (Item.specs_notes.ilike(f'%{query}%'))
        )
    
    if category_filter:
        items_query = items_query.filter_by(category=category_filter)
        
    if room_filter:
        items_query = items_query.filter_by(room=room_filter)
        
    items = items_query.order_by(Item.updated_at.desc()).all()
    
    # Get all categories and rooms for filters/tabs
    categories = db.session.query(Item.category).distinct().all()
    categories = sorted([c[0] for c in categories])
    
    rooms = db.session.query(Item.room).distinct().all()
    rooms = sorted([r[0] for r in rooms])
    
    return render_template('index.html', 
                           items=items, 
                           categories=categories, 
                           rooms=rooms,
                           query=query, 
                           current_category=category_filter,
                           current_room=room_filter)

@app.route('/add', methods=['GET', 'POST'])
def add_item():
    if request.method == 'POST':
        name = request.form['name']
        category = request.form['category']
        quantity = int(request.form['quantity'] or 0)
        room = request.form.get('room', 'Workshop')
        location = request.form['location']
        manufacturer = request.form['manufacturer']
        package_type = request.form['package_type']
        datasheet_url = request.form['datasheet_url']
        specs_notes = request.form['specs_notes']
        
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add timestamp to avoid collisions
                filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_filename = filename
        
        new_item = Item(
            name=name,
            category=category,
            quantity=quantity,
            room=room,
            location=location,
            manufacturer=manufacturer,
            package_type=package_type,
            datasheet_url=datasheet_url,
            specs_notes=specs_notes,
            image_filename=image_filename
        )
        
        db.session.add(new_item)
        db.session.commit()
        flash('Item added successfully!')
        return redirect(url_for('index'))
        
    return render_template('add_item.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_item(id):
    item = Item.query.get_or_404(id)
    if request.method == 'POST':
        item.name = request.form['name']
        item.category = request.form['category']
        item.quantity = int(request.form['quantity'] or 0)
        item.room = request.form.get('room', 'Workshop')
        item.location = request.form['location']
        item.manufacturer = request.form['manufacturer']
        item.package_type = request.form['package_type']
        item.datasheet_url = request.form['datasheet_url']
        item.specs_notes = request.form['specs_notes']
        
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                # Delete old image if it exists
                if item.image_filename:
                    old_path = os.path.join(app.config['UPLOAD_FOLDER'], item.image_filename)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                        
                filename = secure_filename(file.filename)
                filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                item.image_filename = filename
        
        db.session.commit()
        flash('Item updated successfully!')
        return redirect(url_for('index'))
        
    return render_template('edit_item.html', item=item)

@app.route('/delete/<int:id>')
def delete_item(id):
    item = Item.query.get_or_404(id)
    if item.image_filename:
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], item.image_filename)
        if os.path.exists(image_path):
            os.remove(image_path)
            
    db.session.delete(item)
    db.session.commit()
    flash('Item deleted successfully!')
    return redirect(url_for('index'))

@app.route('/item/<int:id>')
def view_item(id):
    item = Item.query.get_or_404(id)
    return render_template('view_item.html', item=item)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10100, debug=True)
