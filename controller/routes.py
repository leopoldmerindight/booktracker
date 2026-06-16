import requests
from flask import Blueprint, render_template, request, redirect, url_for, session, current_app, flash
from model.models import UserModel, BookModel, CommentModel

bp = Blueprint('main', __name__)

@bp.route('/')
def home():
    if 'user_id' not in session:
        return redirect(url_for('main.login'))
    books = BookModel.get_user_books(session['user_id'])
    return render_template('home.html', books=books)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        if UserModel.create_user(email, password): 
            flash('Registro exitoso. Por favor inicia sesión.')
            return redirect(url_for('main.login'))
        flash('El correo ya se encuentra registrado.')
    return render_template('register.html')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = UserModel.authenticate(email, password)
        if user:
            session['user_id'] = user['id']
            session['user_email'] = user['email']
            return redirect(url_for('main.home')) 
        flash('Credenciales incorrectas.')
    return render_template('login.html')

@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.login'))

@bp.route('/search')
def search():
    if 'user_id' not in session:
        return redirect(url_for('main.login'))
    
    query = request.args.get('q', '')
    results = []
    if query:
        
        api_key = current_app.config['GOOGLE_BOOKS_API_KEY']
        url = f"https://www.googleapis.com/books/v1/volumes?q={query}&key={api_key}&maxResults=10"
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                results = response.json().get('items', [])
        except requests.RequestException:
            flash('Error al conectar con el servicio de búsqueda.')
            
    return render_template('search.html', results=results, query=query)

@bp.route('/book/<google_book_id>', methods=['GET', 'POST'])
def book_detail(google_book_id):
    if 'user_id' not in session:
        return redirect(url_for('main.login'))

    api_key = current_app.config['GOOGLE_BOOKS_API_KEY']
    url = f"https://www.googleapis.com/books/v1/volumes/{google_book_id}?key={api_key}"
    response = requests.get(url)
    
    if response.status_code != 200:
        return "Libro no encontrado", 404
        
    book_data = response.json()
    volume_info = book_data.get('volumeInfo', {})
    
   #extraer info de la api
    book_details = {
        
        'title': volume_info.get('title', 'Sin título'),
        'authors': ", ".join(volume_info.get('authors', ['Anónimo'])),
        'published_date': volume_info.get('publishedDate', 'Desconocida'),
        'page_count': volume_info.get('pageCount', 0)
    }

   
    image_url = volume_info.get('imageLinks', {}).get('thumbnail', 'https://via.placeholder.com/128x192?text=Sin+Portada')

    # Procesar acciones
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'save':
           BookModel.add_to_reading_list(
                user_id=session['user_id'], 
                google_book_id=google_book_id, 
                title=book_details['title'],
                authors=book_details['authors'],
                published_date=book_details['published_date'],
                page_count=book_details['page_count'],
                image_url=image_url
            )
        elif action == 'comment':
            text = request.form.get('comment_text')
            if text:
                CommentModel.add_comment(session['user_id'], google_book_id, text)
        elif action == 'update_page':
            current_page = request.form.get('current_page', 0)
            BookModel.update_progress(session['user_id'], google_book_id, int(current_page))
            return redirect(url_for('main.home'))

    saved_books = BookModel.get_user_books(session['user_id'])
    user_book_status = next((b for b in saved_books if b['google_book_id'] == google_book_id), None)
   
    comments = CommentModel.get_comments(session['user_id'], google_book_id)

  
    return render_template('book_detail.html', book=book_details, image_url=image_url, is_saved=user_book_status is not None, progress=user_book_status, comments=comments)

#borrar libro de lista de lectura
@bp.route('/delete/<google_book_id>', methods=['POST'])
def delete_book(google_book_id):
    if 'user_id' not in session:
        return redirect(url_for('main.login'))
    
 
    BookModel.remove_from_reading_list(session['user_id'], google_book_id)
    flash('El libro ha sido eliminado de tu lista de lectura.')
    
    return redirect(url_for('main.home'))