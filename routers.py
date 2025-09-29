import os
import traceback
import uuid
import time
import threading
from flask import Flask, request, jsonify, render_template_string
from schema import QueryInput, QueryOutput
from assestant_agent import create_agent
from all_tools import base_tools
from Tools_rag import create_rag_tool
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Store uploaded files information
uploaded_files = {}

# Enhanced HTML template with file upload functionality
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Assistant - Professional Interface</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {
            --primary-color: #4f46e5;
            --secondary-color: #6366f1;
            --light-color: #f9fafb;
            --dark-color: #1f2937;
            --success-color: #10b981;
            --warning-color: #f59e0b;
            --error-color: #ef4444;
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        body {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        
        .container {
            width: 100%;
            max-width: 1000px;
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            display: flex;
            flex-direction: column;
            height: 90vh;
        }
        
        .header {
            background: var(--primary-color);
            color: white;
            padding: 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        
        .header h1 {
            font-size: 1.5rem;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .status {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.9rem;
        }
        
        .status-dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background-color: var(--success-color);
        }
        
        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f5f7fb;
        }
        
        .message {
            margin-bottom: 20px;
            display: flex;
            flex-direction: column;
        }
        
        .message-user {
            align-items: flex-end;
        }
        
        .message-assistant {
            align-items: flex-start;
        }
        
        .message-content {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 18px;
            margin-bottom: 5px;
            position: relative;
        }
        
        .user-message {
            background: var(--primary-color);
            color: white;
            border-bottom-right-radius: 4px;
        }
        
        .assistant-message {
            background: white;
            color: var(--dark-color);
            border: 1px solid #e5e7eb;
            border-bottom-left-radius: 4px;
        }
        
        .message-time {
            font-size: 0.7rem;
            color: #6b7280;
            margin: 0 8px;
        }
        
        .input-container {
            padding: 20px;
            background: white;
            border-top: 1px solid #e5e7eb;
        }
        
        .file-upload {
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .file-upload-label {
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 10px 15px;
            background: var(--secondary-color);
            color: white;
            border-radius: 6px;
            cursor: pointer;
            transition: background-color 0.2s;
        }
        
        .file-upload-label:hover {
            background: var(--primary-color);
        }
        
        .file-upload input[type="file"] {
            display: none;
        }
        
        .file-info {
            flex: 1;
            padding: 8px 12px;
            border: 1px solid #d1d5db;
            border-radius: 4px;
            background: #f9fafb;
            font-size: 0.9rem;
        }
        
        .remove-file {
            background: var(--error-color);
            color: white;
            border: none;
            padding: 8px 12px;
            border-radius: 4px;
            cursor: pointer;
        }
        
        .text-input {
            display: flex;
            gap: 10px;
        }
        
        .text-input input {
            flex: 1;
            padding: 12px 16px;
            border: 1px solid #d1d5db;
            border-radius: 24px;
            outline: none;
            font-size: 1rem;
        }
        
        .text-input input:focus {
            border-color: var(--primary-color);
        }
        
        .text-input button {
            background: var(--primary-color);
            color: white;
            border: none;
            width: 50px;
            height: 50px;
            border-radius: 50%;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .typing-indicator {
            display: flex;
            padding: 12px 16px;
            background: white;
            border-radius: 18px;
            margin-bottom: 20px;
            align-items: center;
            gap: 8px;
            width: fit-content;
            border: 1px solid #e5e7eb;
        }
        
        .typing-dot {
            width: 8px;
            height: 8px;
            background: #9ca3af;
            border-radius: 50%;
            animation: pulse 1.5s infinite ease-in-out;
        }
        
        .typing-dot:nth-child(2) {
            animation-delay: 0.2s;
        }
        
        .typing-dot:nth-child(3) {
            animation-delay: 0.4s;
        }
        
        @keyframes pulse {
            0%, 100% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.5); opacity: 0.5; }
        }
        
        .markdown-content {
            line-height: 1.6;
        }
        
        .markdown-content h1, .markdown-content h2, .markdown-content h3 {
            margin-top: 1rem;
            margin-bottom: 0.5rem;
        }
        
        .markdown-content p {
            margin-bottom: 1rem;
        }
        
        .markdown-content ul, .markdown-content ol {
            margin-left: 1.5rem;
            margin-bottom: 1rem;
        }
        
        .markdown-content code {
            background: #f3f4f6;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: monospace;
        }
        
        .markdown-content pre {
            background: #1f2937;
            color: #f9fafb;
            padding: 12px;
            border-radius: 6px;
            overflow-x: auto;
            margin-bottom: 1rem;
        }
        
        .markdown-content pre code {
            background: transparent;
            padding: 0;
            color: inherit;
        }
        
        .markdown-content table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 1rem;
        }
        
        .markdown-content th, .markdown-content td {
            border: 1px solid #e5e7eb;
            padding: 8px 12px;
            text-align: left;
        }
        
        .markdown-content th {
            background: #f9fafb;
        }
        
        .upload-status {
            margin-top: 5px;
            font-size: 0.8rem;
            color: var(--success-color);
        }
        
        @media (max-width: 768px) {
            .container {
                height: 95vh;
                border-radius: 0;
            }
            
            body {
                padding: 0;
            }
            
            .message-content {
                max-width: 85%;
            }
            
            .file-upload {
                flex-direction: column;
                align-items: stretch;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1><i class="fas fa-robot"></i> AI Assistant</h1>
            <div class="status">
                <div class="status-dot"></div>
                <span>Connected</span>
            </div>
        </div>
        
        <div class="chat-container" id="chatContainer">
            <div class="message message-assistant">
                <div class="message-content assistant-message">
                    <div class="markdown-content">
                        <p>Hello! I'm your AI assistant. I can help you with:</p>
                        <ul>
                            <li>Answering questions using web search</li>
                            <li>Executing Python code</li>
                            <li>Searching Wikipedia</li>
                            <li>Analyzing uploaded documents (PDF, DOCX, TXT)</li>
                        </ul>
                        <p>Upload a document and ask me questions about it!</p>
                    </div>
                </div>
                <div class="message-time">Just now</div>
            </div>
        </div>
        
        <div class="input-container">
            <div class="file-upload">
                <label for="fileInput" class="file-upload-label">
                    <i class="fas fa-file-upload"></i>
                    Choose Document
                </label>
                <input type="file" id="fileInput" accept=".pdf,.docx,.txt">
                <div class="file-info" id="fileInfo">No file selected</div>
                <button class="remove-file" id="removeFileBtn" style="display: none;">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div id="uploadStatus" class="upload-status"></div>
            
            <div class="text-input">
                <input type="text" id="userInput" placeholder="Type your message here..." />
                <button id="sendButton"><i class="fas fa-paper-plane"></i></button>
            </div>
        </div>
    </div>

    <script>
        const chatContainer = document.getElementById('chatContainer');
        const userInput = document.getElementById('userInput');
        const sendButton = document.getElementById('sendButton');
        const fileInput = document.getElementById('fileInput');
        const fileInfo = document.getElementById('fileInfo');
        const removeFileBtn = document.getElementById('removeFileBtn');
        const uploadStatus = document.getElementById('uploadStatus');
        
        let currentFileId = null;
        let currentFileName = null;
        
        // Function to add a message to the chat
        function addMessage(content, isUser = false) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'message-user' : 'message-assistant'}`;
            
            const messageContent = document.createElement('div');
            messageContent.className = `message-content ${isUser ? 'user-message' : 'assistant-message'}`;
            
            const markdownContent = document.createElement('div');
            markdownContent.className = 'markdown-content';
            markdownContent.innerHTML = content;
            
            messageContent.appendChild(markdownContent);
            messageDiv.appendChild(messageContent);
            
            const timeSpan = document.createElement('div');
            timeSpan.className = 'message-time';
            timeSpan.textContent = new Date().toLocaleTimeString();
            messageDiv.appendChild(timeSpan);
            
            chatContainer.appendChild(messageDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
        
        // Function to show typing indicator
        function showTypingIndicator() {
            const typingDiv = document.createElement('div');
            typingDiv.className = 'message message-assistant';
            typingDiv.id = 'typingIndicator';
            
            const typingContent = document.createElement('div');
            typingContent.className = 'typing-indicator';
            
            for (let i = 0; i < 3; i++) {
                const dot = document.createElement('div');
                dot.className = 'typing-dot';
                typingContent.appendChild(dot);
            }
            
            typingContent.innerHTML += '<span>AI is thinking...</span>';
            typingDiv.appendChild(typingContent);
            chatContainer.appendChild(typingDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
        
        // Function to hide typing indicator
        function hideTypingIndicator() {
            const typingIndicator = document.getElementById('typingIndicator');
            if (typingIndicator) {
                typingIndicator.remove();
            }
        }
        
        // Function to upload file
        async function uploadFile(file) {
            const formData = new FormData();
            formData.append('file', file);
            
            uploadStatus.textContent = 'Uploading file...';
            uploadStatus.style.color = 'var(--warning-color)';
            
            try {
                const response = await fetch('/upload', {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    uploadStatus.textContent = 'File uploaded successfully!';
                    uploadStatus.style.color = 'var(--success-color)';
                    currentFileId = result.file_id;
                    currentFileName = file.name;
                    fileInfo.textContent = file.name;
                    removeFileBtn.style.display = 'block';
                    return true;
                } else {
                    uploadStatus.textContent = 'Error: ' + result.error;
                    uploadStatus.style.color = 'var(--error-color)';
                    return false;
                }
            } catch (error) {
                uploadStatus.textContent = 'Upload failed: ' + error.message;
                uploadStatus.style.color = 'var(--error-color)';
                return false;
            }
        }
        
        // Function to send message to backend
        async function sendMessage() {
            const message = userInput.value.trim();
            if (!message) return;
            
            // Add user message to chat
            addMessage(message, true);
            userInput.value = '';
            
            // Show typing indicator
            showTypingIndicator();
            
            // Prepare request data
            const data = {
                text: message,
                file_id: currentFileId
            };
            
            try {
                // Send request to backend
                const response = await fetch('/query', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                
                // Hide typing indicator
                hideTypingIndicator();
                
                if (response.ok) {
                    // Add assistant response to chat
                    addMessage(result.answer);
                } else {
                    addMessage(`Error: ${result.error}`);
                }
            } catch (error) {
                hideTypingIndicator();
                addMessage('Request failed: ' + error.message);
            }
        }
        
        // Function to remove current file
        function removeFile() {
            if (currentFileId) {
                // Send request to delete the file
                fetch('/delete_file/' + currentFileId, { method: 'DELETE' })
                    .catch(err => console.error('Error deleting file:', err));
            }
            
            currentFileId = null;
            currentFileName = null;
            fileInput.value = '';
            fileInfo.textContent = 'No file selected';
            removeFileBtn.style.display = 'none';
            uploadStatus.textContent = '';
        }
        
        // Event listeners
        sendButton.addEventListener('click', sendMessage);
        userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
        
        fileInput.addEventListener('change', async (e) => {
            if (fileInput.files.length > 0) {
                const file = fileInput.files[0];
                const success = await uploadFile(file);
                if (!success) {
                    fileInput.value = '';
                }
            }
        });
        
        removeFileBtn.addEventListener('click', removeFile);
    </script>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
            
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
            
        # Check file extension
        allowed_extensions = {'.pdf', '.docx', '.txt'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in allowed_extensions:
            return jsonify({'error': 'File type not allowed. Please upload PDF, DOCX, or TXT files.'}), 400
            
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        
        # Save the file
        filename = f"{file_id}{file_ext}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Store file information
        uploaded_files[file_id] = {
            'path': filepath,
            'filename': file.filename,
            'upload_time': time.time()
        }
        
        return jsonify({'file_id': file_id, 'filename': file.filename})
        
    except Exception as e:
        app.logger.error(f"Error uploading file: {str(e)}")
        return jsonify({'error': 'Failed to upload file'}), 500

@app.route('/delete_file/<file_id>', methods=['DELETE'])
def delete_file(file_id):
    try:
        if file_id in uploaded_files:
            filepath = uploaded_files[file_id]['path']
            if os.path.exists(filepath):
                os.remove(filepath)
            del uploaded_files[file_id]
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        app.logger.error(f"Error deleting file: {str(e)}")
        return jsonify({'error': 'Failed to delete file'}), 500

def process_query(query_input: QueryInput) -> str:
    try:
        # Create base tools list
        tools = base_tools.copy()
        
        # Add RAG tool if file_id is provided
        file_path = None
        if query_input.file_id and query_input.file_id in uploaded_files:
            file_path = uploaded_files[query_input.file_id]['path']
        
        if file_path and os.path.exists(file_path):
            rag_tool = create_rag_tool(file_path)
            if rag_tool:
                tools.append(rag_tool)
            else:
                return "Error: Could not process the provided document."

        # Create agent with appropriate tools
        agent = create_agent(tools)

        messages = []
        if query_input.text:
            messages.append(("user", query_input.text))

        result = agent.invoke({"messages": messages})
        return result["messages"][-1].content
        
    except Exception as e:
        # Log the full error with traceback
        app.logger.error(f"Error in process_query: {str(e)}")
        app.logger.error(traceback.format_exc())
        return f"An error occurred while processing your request: {str(e)}"

@app.route('/query', methods=['POST'])
def query_handler():
    try:
        # Check if request has JSON data
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
            
        data = request.get_json()
        
        # Create QueryInput with file_id
        query_input = QueryInput(
            text=data.get('text'),
            file_id=data.get('file_id')  # Use file_id instead of file_path
        )
        
    except Exception as e:
        app.logger.error(f"Error parsing request: {str(e)}")
        return jsonify({"error": f"Invalid request format: {str(e)}"}), 400

    try:
        answer = process_query(query_input)
        result = QueryOutput(answer=answer)
        return jsonify(result.dict())
        
    except Exception as e:
        app.logger.error(f"Error in query_handler: {str(e)}")
        app.logger.error(traceback.format_exc())
        return jsonify({"error": "Internal server error"}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

# Cleanup function to remove old files
def cleanup_old_files():
    try:
        current_time = time.time()
        for file_id, file_info in list(uploaded_files.items()):
            # Remove files older than 1 hour
            if current_time - file_info['upload_time'] > 3600:
                if os.path.exists(file_info['path']):
                    os.remove(file_info['path'])
                del uploaded_files[file_id]
    except Exception as e:
        app.logger.error(f"Error in cleanup: {str(e)}")

if __name__ == '__main__':
    # Start cleanup thread
    def cleanup_thread():
        while True:
            cleanup_old_files()
            time.sleep(300)  # Run every 5 minutes
    
    thread = threading.Thread(target=cleanup_thread)
    thread.daemon = True
    thread.start()
    
    # Set up logging
    import logging
    logging.basicConfig(level=logging.INFO)
    
    app.run(debug=True, host='0.0.0.0', port=5000)