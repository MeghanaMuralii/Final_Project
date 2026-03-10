from flask import Flask, request, redirect, url_for, render_template_string
from flask_login import LoginManager, login_user

app = Flask(__name__)
app.secret_key = 'test_key'

login_manager = LoginManager()
login_manager.init_app(app)

@app.route('/test-login', methods=['GET', 'POST'])
def test_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        print(f"Test login - Username: '{username}', Password: '{password}'")
        
        if username == 'admin' and password == 'admin123':
            print("SUCCESS: Admin credentials work!")
            return "Login successful! Admin credentials are correct."
        else:
            print(f"FAILED: Username: '{username}', Password: '{password}'")
            return f"Login failed! Try again.<br>Username: '{username}'<br>Password: '{password}'"
    
    return '''
    <h1>Test Admin Login</h1>
    <form method="post">
        Username: <input type="text" name="username" value="admin"><br><br>
        Password: <input type="password" name="password" value="admin123"><br><br>
        <input type="submit" value="Test Login">
    </form>
    '''

if __name__ == '__main__':
    print("Test server running on http://127.0.0.1:5001")
    print("Use this to test admin credentials")
    app.run(port=5001, debug=True)
