# Workshop Inventory Management System
<img width="958" height="404" alt="Screenshot" src="https://github.com/user-attachments/assets/ad315499-778e-458a-bb4d-ae4e2c29309d" />

A sleek, dark-themed web application for tracking electronic components, tools, and workshop materials. Built with Python and Flask, it provides an efficient way to manage inventory across multiple rooms and locations.

![Dark Theme UI](https://img.shields.io/badge/Theme-Dark-blueviolet)
![Flask](https://img.shields.io/badge/Framework-Flask-black)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)

## 🚀 Features

-   **Inventory Tracking:** Add, edit, and delete items with detailed metadata (Name, Category, Quantity, Room, Location, Manufacturer, etc.).
-   **Image Support:** Upload photos for each item to easily identify parts visually.
-   **Excel Integration:**
    -   **Export:** Download your entire inventory as an `.xlsx` file.
    -   **Import:** Bulk-add items by uploading an Excel spreadsheet.
-   **Powerful Search & Filters:**
    -   Full-text search across names, locations, and notes.
    -   Filter by Category or Room using intuitive tabs.
-   **Modern Dark UI:** A custom, responsive dark theme optimized for workshop environments.
-   **Auto-Migrations:** Automatically handles basic database schema updates (like adding new columns).

## 🛠️ Tech Stack

-   **Backend:** Python 3, Flask
-   **Database:** SQLAlchemy (SQLite)
-   **Data Processing:** Pandas, Openpyxl
-   **Frontend:** HTML5, Jinja2, Vanilla CSS3 (Custom Dark Theme)
-   **Image Handling:** Pillow

## 📋 Prerequisites

-   Python 3.8 or higher
-   pip (Python package installer)

## 🔧 Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd Inventory
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the application:**
    ```bash
    python app.py
    ```

4.  **Access the web interface:**
    Open your browser and navigate to `http://localhost:10100`.

## 📂 Project Structure

```text
Inventory/
├── app.py              # Main application logic and routes
├── models.py           # Database schema definitions
├── requirements.txt    # Python dependencies
├── static/
│   ├── style.css       # Custom dark theme CSS
│   └── uploads/        # User-uploaded item images
├── templates/          # HTML templates (Jinja2)
│   ├── base.html       # Layout template
│   ├── index.html      # Dashboard/Inventory list
│   └── ...             # Add, Edit, View pages
└── instance/           # SQLite database storage
```

## 📝 License

This project is open-source and available under the MIT License.
