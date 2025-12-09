from flask import Flask, request, jsonify
from flask_mysqldb import MySQL
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import timedelta

app = Flask(__name__) 

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'classicmodels'
mysql = MySQL(app)

# JWT Configuration
app.config['JWT_SECRET_KEY'] = 'mysecretkey' 
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
jwt = JWTManager(app)

# HOME ROUTE
@app.route('/')
def home():
    return "Hello, Flask! Use /login to get a token, then use /customers to access CRUD operations"

# LOGIN - Get JWT token
@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # Simple authentication
        if username == 'admin' and password == 'root':
            access_token = create_access_token(identity=username)
            return jsonify({'access_token': access_token}), 200
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# CREATE Add  customer
@app.route('/customers', methods=['POST'])
@jwt_required()
def create_customer():
    try:
        data = request.get_json()
        customerName = data.get('customerName')
        contactFirstName = data.get('contactFirstName')
        contactLastName = data.get('contactLastName')
        phone = data.get('phone')
        addressLine1 = data.get('addressLine1')
        addressLine2 = data.get('addressLine2')
        city = data.get('city')
        state = data.get('state')
        postalCode = data.get('postalCode')
        country = data.get('country')
        salesRepEmployeeNumber = data.get('salesRepEmployeeNumber')
        creditLimit = data.get('creditLimit')
        
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO customers (customerName, contactFirstName, contactLastName, phone, addressLine1, addressLine2, city, state, postalCode, country, salesRepEmployeeNumber, creditLimit) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (customerName, contactFirstName, contactLastName, phone, addressLine1, addressLine2, city, state, postalCode, country, salesRepEmployeeNumber, creditLimit))
        mysql.connection.commit()
        cur.close()
        
        return jsonify({'message': 'Customer created successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# READ all customers
@app.route('/customers', methods=['GET'])
@jwt_required()
def get_customers():
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT customerNumber, customerName, contactFirstName, contactLastName, phone, addressLine1, addressLine2, city, state, postalCode, country, salesRepEmployeeNumber, creditLimit FROM customers")
        customers = cur.fetchall()
        cur.close()
        
        return jsonify(customers), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# READ - Get ID
@app.route('/customers/<int:customer_id>', methods=['GET'])
@jwt_required()
def get_customer(customer_id):
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT customerNumber, customerName, contactFirstName, contactLastName, phone, addressLine1, addressLine2, city, state, postalCode, country, salesRepEmployeeNumber, creditLimit FROM customers WHERE customerNumber = %s", (customer_id,))
        customer = cur.fetchone()
        cur.close()
        
        if customer:
            return jsonify(customer), 200
        else:
            return jsonify({'message': 'Customer not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# UPDATE customer
@app.route('/customers/<int:customer_id>', methods=['PUT'])
@jwt_required()
def update_customer(customer_id):
    try:
        data = request.get_json()
        customerName = data.get('customerName')
        contactFirstName = data.get('contactFirstName')
        contactLastName = data.get('contactLastName')
        phone = data.get('phone')
        addressLine1 = data.get('addressLine1')
        addressLine2 = data.get('addressLine2')
        city = data.get('city')
        state = data.get('state')
        postalCode = data.get('postalCode')
        country = data.get('country')
        salesRepEmployeeNumber = data.get('salesRepEmployeeNumber')
        creditLimit = data.get('creditLimit')
        
        cur = mysql.connection.cursor()
        cur.execute("UPDATE customers SET customerName = %s, contactFirstName = %s, contactLastName = %s, phone = %s, addressLine1 = %s, addressLine2 = %s, city = %s, state = %s, postalCode = %s, country = %s, salesRepEmployeeNumber = %s, creditLimit = %s WHERE customerNumber = %s",
                    (customerName, contactFirstName, contactLastName, phone, addressLine1, addressLine2, city, state, postalCode, country, salesRepEmployeeNumber, creditLimit, customer_id))
        mysql.connection.commit()
        cur.close()
        
        return jsonify({'message': 'Customer updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# DELETE - Remove a customer
@app.route('/customers/<int:customer_id>', methods=['DELETE'])
@jwt_required()
def delete_customer(customer_id):
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM customers WHERE customerNumber = %s", (customer_id,))
        mysql.connection.commit()
        cur.close()
        
        return jsonify({'message': 'Customer deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# SEARCH name
@app.route('/customers/search/by-name', methods=['GET'])
@jwt_required()
def search_by_name():
    try:
        name = request.args.get('name', '')
        if not name:
            return jsonify({'error': 'Please provide a name parameter'}), 400
        
        cur = mysql.connection.cursor()
        cur.execute("SELECT customerNumber, customerName, contactFirstName, contactLastName, phone, addressLine1, addressLine2, city, state, postalCode, country, salesRepEmployeeNumber, creditLimit FROM customers WHERE customerName LIKE %s", ('%' + name + '%',))
        customers = cur.fetchall()
        cur.close()
        
        return jsonify(customers), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# SEARCH city
@app.route('/customers/search/by-city', methods=['GET'])
@jwt_required()
def search_by_city():
    try:
        city = request.args.get('city', '')
        if not city:
            return jsonify({'error': 'Please provide a city parameter'}), 400
        
        cur = mysql.connection.cursor()
        cur.execute("SELECT customerNumber, customerName, contactFirstName, contactLastName, phone, addressLine1, addressLine2, city, state, postalCode, country, salesRepEmployeeNumber, creditLimit FROM customers WHERE city LIKE %s", ('%' + city + '%',))
        customers = cur.fetchall()
        cur.close()
        
        return jsonify(customers), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)