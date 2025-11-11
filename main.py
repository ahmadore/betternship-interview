from flask import Flask, jsonify, request

app = Flask(__name__)


db = {'users': {}, 'books': {}, "borrowed": {}}

def id_gen():
    """
    Auto increment ID generator
    """
    i = 1
    while True:
        yield i
        i += i

book_id_gen = id_gen()
user_id_gen = id_gen()


@app.get('/')
def index():
    return jsonify({"message": "App is running successfully"})

@app.post('/books')
def register_book():
    data = request.get_json()
    title = data.get('title', None)
    author = data.get('author', None)
    if title is None:
        return jsonify({"message": "Book title is required"}), 400
    if author is None:
        return jsonify({"message": "Book author is required"}), 400
    book_id = next(book_id_gen)
    book = {
        "id": book_id,
        "title": title,
        "author": author,
        "available": True,
        "borrower_id": None
    }
    db['books'][book_id] = book
    return jsonify({'message': "Book created successfully", "data": book}), 201


@app.get('/books')
def get_books():
    books = db.get('books', {}).values() # list of books
    return jsonify({'data': list(books)}), 200


@app.post('/users')
def register_user():
    data = request.get_json()
    name = data.get('name', None)
    if not name:
        return jsonify({"message": "User name is required"}), 400
    user_id = next(user_id_gen)
    user = {'id': user_id, 'name': name, "books": []}
    db['users'][user_id] = user
    return jsonify({"message": "user added successfully", "data": user}), 201


@app.post('/borrow')
def borrow_book():
    data = request.get_json()
    user_id = data.get("userId", None)
    book_id = data.get("bookId", None)
    if not user_id:
        return jsonify({"message": "userId field is required"}), 400
    if not book_id:
        return jsonify({"message": "bookId field is required"}), 400
    book = db.get('books').get(book_id, None)
    user = db.get('users').get(user_id, None)
    if book is None:
        return jsonify({"message": f"book with id ({book_id}) does not exist"}), 400
    if user is None:
        return jsonify({"message": f'user with id ({user_id}) does not exist'}), 400
    if book.get("available"):
        book['available'] = False
        user['books'].append(book_id)
        return jsonify({"message": "Book borrowed successfully"}), 200
    else:
        return jsonify({"message": "Book is currently not available"}), 400

@app.get('/users/<int:id>/borrowed')
def user_books(id):
    user = db.get('users').get(id, None)
    if not user:
        return jsonify({"message": f'user with id ({id}) does not exist'}), 400
    book_ids = user.get('books')
    books = db.get('books')
    borrowed_books = [book for _id, book in books.items() if _id in book_ids]
    return jsonify({"data": borrowed_books}), 200



if __name__ == '__main__':
    app.run(debug=True)