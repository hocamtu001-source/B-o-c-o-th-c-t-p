import os
import sqlite3
from flask import Flask, render_template_string, request, jsonify
from flask_mail import Mail, Message

app = Flask(__name__)

# Flask-Mail configuration to send emails
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'hocamtu001@gmail.com'  # Replace with your email
app.config['MAIL_PASSWORD'] = 'soft ivdv txih mrxa'  # Replace with your app password
app.config['MAIL_DEFAULT_SENDER'] = 'hocamtu001@gmail.com'
mail = Mail(app)

# Database initialization function
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            service_type TEXT NOT NULL,
            message TEXT,
            status TEXT DEFAULT 'Pending',
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

# HTML, CSS, and JavaScript for the main interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Service Request Form</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: 'Inter', sans-serif;
        }
        /* CSS for notification popup */
        #notification-popup {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.5);
            display: none;
            justify-content: center;
            align-items: center;
            z-index: 1000;
            backdrop-filter: blur(5px);
            opacity: 0;
            transform: scale(0.9);
            transition: opacity 0.3s ease, transform 0.3s ease;
        }
        #notification-popup.show-popup {
            opacity: 1;
            transform: scale(1);
        }
        .error-message {
            display: none;
        }
    </style>
</head>
<body class="bg-gray-100 flex items-center justify-center min-h-screen p-4">
    <div class="bg-white p-8 rounded-2xl shadow-xl max-w-lg w-full">
        <h1 class="text-3xl font-bold text-center text-gray-800 mb-6">Service Registration</h1>
        <p class="text-center text-gray-600 mb-8">
            Please fill in your details so we can contact you and provide consultation.
        </p>

        <form id="service-form" class="space-y-6">
            <div>
                <label for="name" class="block text-gray-700 text-sm font-semibold mb-2">Full Name</label>
                <input type="text" id="name" name="name" class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" required>
            </div>
            <div>
                <label for="email" class="block text-gray-700 text-sm font-semibold mb-2">Email</label>
                <input type="email" id="email" name="email" class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" required>
                <p id="email-error" class="text-sm text-red-500 mt-1 error-message">Invalid email format.</p>
            </div>
            <div>
                <label for="phone" class="block text-gray-700 text-sm font-semibold mb-2">Phone Number</label>
                <input type="tel" id="phone" name="phone" class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" required>
                <p id="phone-error" class="text-sm text-red-500 mt-1 error-message">Phone number must have 10-11 digits.</p>
            </div>
            <div>
                <label for="service_type" class="block text-gray-700 text-sm font-semibold mb-2">Service Type</label>
                <select id="service_type" name="service_type" class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" required>
                    <option value="">-- Select a service --</option>
                    <option value="AI/ML Solution Consulting">AI/ML Solution Consulting</option>
                    <option value="Software Development">Software Development</option>
                    <option value="Blockchain Integration">Blockchain Integration</option>
                    <option value="Other">Other</option>
                </select>
            </div>
            <div>
                <label for="message" class="block text-gray-700 text-sm font-semibold mb-2">Request Content</label>
                <textarea id="message" name="message" rows="4" class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" required></textarea>
            </div>
            <div class="text-center">
                <button type="submit" id="submit-button" class="w-full bg-blue-600 text-white font-bold py-3 px-6 rounded-lg hover:bg-blue-700 transition duration-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 shadow-md">
                    Submit Request
                </button>
            </div>
        </form>
    </div>

    <!-- Notification popup -->
    <div id="notification-popup" class="hidden">
        <div class="bg-white p-8 rounded-lg shadow-2xl text-center max-w-xs w-full">
            <h2 id="popup-title" class="text-xl font-bold mb-4 text-green-600"></h2>
            <p id="popup-message" class="text-gray-700 mb-6"></p>
            <button id="close-popup" class="bg-blue-600 text-white font-semibold py-2 px-4 rounded-lg hover:bg-blue-700 transition duration-300">Close</button>
        </div>
    </div>

    <script>
        const form = document.getElementById('service-form');
        const emailInput = document.getElementById('email');
        const phoneInput = document.getElementById('phone');
        const submitButton = document.getElementById('submit-button');
        const emailError = document.getElementById('email-error');
        const phoneError = document.getElementById('phone-error');
        const popup = document.getElementById('notification-popup');
        const popupTitle = document.getElementById('popup-title');
        const popupMessage = document.getElementById('popup-message');

        function validateEmail() {
            const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
            if (emailRegex.test(emailInput.value)) {
                emailError.classList.add('error-message');
                return true;
            } else {
                emailError.classList.remove('error-message');
                return false;
            }
        }

        function validatePhone() {
            const phoneRegex = /^\d{10,11}$/;
            if (phoneRegex.test(phoneInput.value)) {
                phoneError.classList.add('error-message');
                return true;
            } else {
                phoneError.classList.remove('error-message');
                return false;
            }
        }

        function validateForm() {
            const isEmailValid = validateEmail();
            const isPhoneValid = validatePhone();
            const isFormComplete = form.checkValidity();
            submitButton.disabled = !(isEmailValid && isPhoneValid && isFormComplete);
        }

        emailInput.addEventListener('input', validateForm);
        phoneInput.addEventListener('input', validateForm);
        form.addEventListener('change', validateForm); // Check other fields

        document.getElementById('service-form').addEventListener('submit', async function(event) {
            event.preventDefault();

            if (!validateEmail() || !validatePhone()) {
                return; // Prevent form submission if not valid
            }

            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            try {
                const response = await fetch('/submit', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();
                
                if (response.ok) {
                    popupTitle.textContent = "Success!";
                    popupMessage.textContent = result.message;
                    form.reset(); // Clear the form after successful submission
                    submitButton.disabled = true; // Disable button after reset
                } else {
                    popupTitle.textContent = "Error!";
                    popupMessage.textContent = `An error occurred: ${result.error || 'Please try again.'}`;
                }
            } catch (error) {
                console.error('Error submitting request:', error);
                popupTitle.textContent = "Error!";
                popupMessage.textContent = 'Sorry, an error occurred while connecting to the service.';
            } finally {
                popup.classList.add('show-popup');
                popup.style.display = "flex";
            }
        });

        document.getElementById('close-popup').addEventListener('click', function() {
            popup.classList.remove('show-popup');
            setTimeout(() => {
                popup.style.display = "none";
            }, 300); // Wait for the animation to finish before hiding
        });
        
        // Disable the button initially
        submitButton.disabled = true;
    </script>
</body>
</html>
"""

# HTML Template for the requests display page
REQUESTS_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Request List</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: 'Inter', sans-serif;
        }
        .table-container {
            max-height: 65vh; /* Adjusted for filter menu */
            overflow-y: auto;
            overflow-x: auto; /* Thêm tính năng cuộn ngang */
        }
        /* Custom styles for confirmation modal */
        #confirm-modal {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.5);
            display: none;
            justify-content: center;
            align-items: center;
            z-index: 2000;
        }
    </style>
</head>
<body class="bg-gray-100 flex flex-col items-center p-8 min-h-screen">
    <div class="bg-white p-8 rounded-2xl shadow-xl w-full max-w-7xl">
        <h1 class="text-3xl font-bold text-center text-gray-800 mb-6">Received Service Requests</h1>
        <p class="text-center text-gray-600 mb-8">
            Below is a list of all requests saved in the database.
        </p>

        <!-- Filter and Action Section -->
        <div class="flex justify-between items-center mb-6">
            <div class="flex items-center space-x-2">
                <label for="status-filter" class="text-gray-700 font-semibold">Filter by Status:</label>
                <select id="status-filter" onchange="filterRequests()" class="p-2 border border-gray-300 rounded-lg">
                    <option value="All">All</option>
                    <option value="Pending">Pending</option>
                    <option value="In Progress">In Progress</option>
                    <option value="Completed">Completed</option>
                    <option value="Cancelled">Cancelled</option>
                </select>
            </div>
        </div>

        <div class="table-container border border-gray-200 rounded-lg">
            <table class="min-w-full divide-y divide-gray-200">
                <thead class="bg-gray-50 sticky top-0">
                    <tr>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            ID
                        </th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Full Name
                        </th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Email
                        </th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Phone Number
                        </th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Service Type
                        </th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Request Content
                        </th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Actions
                        </th>
                    </tr>
                </thead>
                <tbody class="bg-white divide-y divide-gray-200" id="requests-table-body">
                    {% for row in requests %}
                    <tr class="hover:bg-gray-100 transition duration-150" data-status="{{ row[6] }}">
                        <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{{ row[0] }}</td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{{ row[1] }}</td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{{ row[2] }}</td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{{ row[3] }}</td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{{ row[4] }}</td>
                        <td class="px-6 py-4 text-sm text-gray-500 max-w-xs overflow-hidden truncate">{{ row[5] }}</td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 flex items-center space-x-2">
                            <select onchange="updateStatus(this)" data-id="{{ row[0] }}" class="p-2 border border-gray-300 rounded-lg">
                                <option value="Pending" {% if row[6] == 'Pending' %}selected{% endif %}>Pending</option>
                                <option value="In Progress" {% if row[6] == 'In Progress' %}selected{% endif %}>In Progress</option>
                                <option value="Completed" {% if row[6] == 'Completed' %}selected{% endif %}>Completed</option>
                                <option value="Cancelled" {% if row[6] == 'Cancelled' %}selected{% endif %}>Cancelled</option>
                            </select>
                            <button onclick="showDeleteConfirmation({{ row[0] }})" class="bg-red-500 text-white font-semibold py-2 px-4 rounded-lg hover:bg-red-600 transition duration-300 shadow-md">
                                Delete
                            </button>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        
        <div class="mt-8 text-center">
            <a href="/" class="bg-blue-600 text-white font-bold py-3 px-6 rounded-lg hover:bg-blue-700 transition duration-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 shadow-md">
                Back to Home Page
            </a>
        </div>
    </div>
    
    <!-- Confirmation Modal for Delete -->
    <div id="confirm-modal" class="hidden">
        <div class="bg-white p-8 rounded-lg shadow-2xl text-center max-w-xs w-full">
            <h2 class="text-xl font-bold mb-4 text-gray-800">Confirm Deletion</h2>
            <p class="text-gray-700 mb-6">Are you sure you want to delete this request? This action cannot be undone.</p>
            <div class="flex justify-center space-x-4">
                <button id="confirm-delete" class="bg-red-600 text-white font-semibold py-2 px-4 rounded-lg hover:bg-red-700 transition duration-300">Yes, Delete</button>
                <button id="cancel-delete" class="bg-gray-300 text-gray-800 font-semibold py-2 px-4 rounded-lg hover:bg-gray-400 transition duration-300">Cancel</button>
            </div>
        </div>
    </div>
    
    <script>
        const tableBody = document.getElementById('requests-table-body');
        const confirmModal = document.getElementById('confirm-modal');
        const confirmDeleteBtn = document.getElementById('confirm-delete');
        const cancelDeleteBtn = document.getElementById('cancel-delete');
        let requestIdToDelete = null;

        // Function to update the status via API
        async function updateStatus(selectElement) {
            const requestId = selectElement.getAttribute('data-id');
            const newStatus = selectElement.value;
            
            // Apply color based on new status
            applyStatusColor(selectElement, newStatus);

            try {
                const response = await fetch('/update_status', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ id: requestId, status: newStatus })
                });

                if (response.ok) {
                    console.log('Status updated successfully');
                } else {
                    const result = await response.json();
                    console.error('Failed to update status:', result.error);
                    // alert('Failed to update status: ' + result.error);
                }
            } catch (error) {
                console.error('Network error:', error);
                // alert('An error occurred. Please check the network connection.');
            }
        }
        
        // Function to apply the correct Tailwind CSS class to the select element
        function applyStatusColor(selectElement, status) {
            // Remove all existing color classes first
            const statusClasses = ['bg-yellow-100', 'bg-blue-100', 'bg-green-100', 'bg-red-100'];
            selectElement.classList.remove(...statusClasses);
            
            // Add the new class based on the status
            if (status === 'Pending') {
                selectElement.classList.add('bg-yellow-100');
            } else if (status === 'In Progress') {
                selectElement.classList.add('bg-blue-100');
            } else if (status === 'Completed') {
                selectElement.classList.add('bg-green-100');
            } else if (status === 'Cancelled') {
                selectElement.classList.add('bg-red-100');
            }
        }
        
        // Function to show the custom confirmation modal
        function showDeleteConfirmation(id) {
            requestIdToDelete = id;
            confirmModal.style.display = 'flex';
        }
        
        // Function to hide the custom confirmation modal
        function hideDeleteConfirmation() {
            confirmModal.style.display = 'none';
            requestIdToDelete = null;
        }

        // Handle the delete confirmation
        confirmDeleteBtn.addEventListener('click', async () => {
            if (requestIdToDelete !== null) {
                await deleteRequest(requestIdToDelete);
                hideDeleteConfirmation();
            }
        });
        
        // Handle the delete cancellation
        cancelDeleteBtn.addEventListener('click', hideDeleteConfirmation);

        // Function to delete a request via API
        async function deleteRequest(id) {
            try {
                const response = await fetch('/delete_request', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ id: id })
                });

                if (response.ok) {
                    // Refresh the page or remove the row from the table
                    location.reload(); 
                    console.log(`Request with ID ${id} deleted successfully.`);
                } else {
                    const result = await response.json();
                    console.error('Failed to delete request:', result.error);
                    // alert('Failed to delete request: ' + result.error);
                }
            } catch (error) {
                console.error('Network error:', error);
                // alert('An error occurred. Please check the network connection.');
            }
        }
        
        // Function to filter requests by status
        function filterRequests() {
            const filterValue = document.getElementById('status-filter').value;
            const rows = tableBody.getElementsByTagName('tr');
            
            for (let i = 0; i < rows.length; i++) {
                const row = rows[i];
                const status = row.getAttribute('data-status');
                
                if (filterValue === 'All' || status === filterValue) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            }
        }

        // Apply initial colors on page load
        document.querySelectorAll('select').forEach(selectElement => {
            applyStatusColor(selectElement, selectElement.value);
        });
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    """Main route to display the web page."""
    return render_template_string(HTML_TEMPLATE)

@app.route("/submit", methods=["POST"])
def submit_request():
    """
    Route to process service requests from the user.
    It sends a confirmation email to the client and a notification email to the admin,
    while also saving the request to the database.
    """
    try:
        data = request.get_json()
        
        name = data.get('name')
        email_client = data.get('email')
        phone = data.get('phone')
        service_type = data.get('service_type')
        message_content = data.get('message')

        # Save request to database
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO requests (name, email, phone, service_type, message) VALUES (?, ?, ?, ?, ?)",
            (name, email_client, phone, service_type, message_content)
        )
        conn.commit()
        conn.close()

        # Send an automatic confirmation email to the client
        customer_msg = Message(
            subject=f"Confirmation of your service request",
            recipients=[email_client],
            sender=app.config['MAIL_DEFAULT_SENDER'],
            body=f"""
                Hi {name},

                We have received your service request and will contact you shortly.

                Your request details:
                - Service Type: {service_type}
                - Content: {message_content}

                Thank you for trusting our service!
                ---
                This is an automated email. Please do not reply to this email.
            """
        )
        mail.send(customer_msg)

        # Send a notification email to you (the admin)
        admin_msg = Message(
            subject=f"New Service Request from: {name}",
            recipients=[app.config['MAIL_DEFAULT_SENDER']],
            sender=app.config['MAIL_DEFAULT_SENDER'],
            body=f"""
                Hello,
                You have a new service request from the website:
                - Client Name: {name}
                - Email: {email_client}
                - Phone Number: {phone}
                - Service Type: {service_type}
                - Request Content:
                {message_content}
                ---
                This is an automated email from the website.
            """
        )
        mail.send(admin_msg)
        
        return jsonify({
            "success": True,
            "message": f"Thank you {name}! Your request has been sent successfully. Please check your email for a confirmation."
        }), 200

    except Exception as e:
        print(f"Error submitting request: {e}")
        return jsonify({
            "success": False,
            "error": "Error submitting the request, please try again later."
        }), 500

@app.route("/requests")
def view_requests():
    """
    Route to display all requests saved in the database.
    """
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM requests ORDER BY timestamp DESC")
        requests_data = cursor.fetchall()
        conn.close()
        return render_template_string(REQUESTS_TEMPLATE, requests=requests_data)
    except sqlite3.Error as e:
        return f"Database error: {e}", 500

@app.route("/update_status", methods=["POST"])
def update_status():
    """
    API endpoint to update the status of a specific request.
    """
    try:
        data = request.get_json()
        request_id = data.get('id')
        new_status = data.get('status')

        if not request_id or not new_status:
            return jsonify({"success": False, "error": "Missing request ID or status."}), 400

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE requests SET status = ? WHERE id = ?",
            (new_status, request_id)
        )
        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": "Status updated successfully."}), 200

    except Exception as e:
        print(f"Error updating status: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/delete_request", methods=["POST"])
def delete_request():
    """
    API endpoint to delete a specific request.
    """
    try:
        data = request.get_json()
        request_id = data.get('id')

        if not request_id:
            return jsonify({"success": False, "error": "Missing request ID."}), 400

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("DELETE FROM requests WHERE id = ?", (request_id,))
        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": "Request deleted successfully."}), 200

    except Exception as e:
        print(f"Error deleting request: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    init_db()  # Initialize the database when the application runs
    app.run(port=5000, debug=True)
