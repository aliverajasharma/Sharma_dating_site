// Document ready function
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Form validation
    var forms = document.querySelectorAll('.needs-validation');
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
    
    // Image preview for file uploads
    document.querySelectorAll('.img-preview').forEach(function(input) {
        input.addEventListener('change', function(e) {
            if (e.target.files && e.target.files[0]) {
                var reader = new FileReader();
                var preview = document.getElementById(e.target.dataset.preview);
                
                reader.onload = function(e) {
                    preview.src = e.target.result;
                    preview.style.display = 'block';
                };
                
                reader.readAsDataURL(e.target.files[0]);
            }
        });
    });
    
    // Auto-scroll for chat containers
    var chatContainers = document.querySelectorAll('.chat-container');
    chatContainers.forEach(function(container) {
        container.scrollTop = container.scrollHeight;
    });
    
    // Real-time chat functionality (would be connected to WebSockets in production)
    var messageForms = document.querySelectorAll('#message-form');
    messageForms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            var formData = new FormData(form);
            var messageInput = form.querySelector('textarea[name="content"]');
            
            // In a real app, this would be an AJAX call to the server
            // For demo purposes, we'll just append the message to the chat
            if (messageInput.value.trim() !== '') {
                var chatContainer = document.querySelector('.chat-container');
                var newMessage = document.createElement('div');
                newMessage.className = 'message sent mb-3';
                newMessage.innerHTML = `
                    <div class="message-content">
                        <p class="mb-1">${messageInput.value}</p>
                        <small class="text-muted">Just now</small>
                    </div>
                `;
                chatContainer.appendChild(newMessage);
                chatContainer.scrollTop = chatContainer.scrollHeight;
                messageInput.value = '';
            }
        });
    });
});