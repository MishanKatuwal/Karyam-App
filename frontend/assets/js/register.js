document.addEventListener('DOMContentLoaded', function() {
    // Toggle password visibility
    const togglePasswordButtons = document.querySelectorAll('.toggle-password');
    
    togglePasswordButtons.forEach(button => {
        button.addEventListener('click', function() {
            const passwordInput = this.previousElementSibling;
            const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordInput.setAttribute('type', type);
            
            // Toggle eye icon
            const eyeIcon = this.querySelector('i');
            eyeIcon.classList.toggle('fa-eye');
            eyeIcon.classList.toggle('fa-eye-slash');
        });
    });
    
    // Password strength meter
    const passwordInput = document.getElementById('password');
    const strengthMeter = document.querySelector('.strength-meter-fill');
    const strengthText = document.querySelector('.strength-text span');
    
    if (passwordInput && strengthMeter && strengthText) {
        passwordInput.addEventListener('input', function() {
            const password = this.value;
            const strength = calculatePasswordStrength(password);
            
            // Update strength meter
            strengthMeter.setAttribute('data-strength', strength);
            
            // Update strength text
            const strengthLabels = ['Weak', 'Fair', 'Good', 'Strong', 'Very Strong'];
            strengthText.textContent = strengthLabels[strength];
        });
    }
    
    // Calculate password strength (0-4)
    function calculatePasswordStrength(password) {
        let strength = 0;
        
        // Length check
        if (password.length >= 8) strength += 1;
        
        // Contains lowercase and uppercase
        if (/[a-z]/.test(password) && /[A-Z]/.test(password)) strength += 1;
        
        // Contains numbers
        if (/\d/.test(password)) strength += 1;
        
        // Contains special characters
        if (/[^a-zA-Z0-9]/.test(password)) strength += 1;
        
        return strength;
    }
    
    // Form validation
    const registerForm = document.getElementById('register-form');
    
    if (registerForm) {
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            // Reset previous error messages
            document.querySelectorAll('.error-message').forEach(el => el.remove());
            document.querySelectorAll('.form-group.error').forEach(el => el.classList.remove('error'));
            
            // Get form data
            const firstName = document.getElementById('first_name').value;
            const lastName = document.getElementById('last_name').value;
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            const password2 = document.getElementById('password2').value;
            const userType = document.querySelector('input[name="user_type"]:checked').value;
            const termsChecked = document.getElementById('terms').checked;
            
            // Validate form
            let isValid = true;
            
            // Check if passwords match
            if (password !== password2) {
                showError('password2', 'Passwords do not match');
                isValid = false;
            }
            
            // Check if terms are accepted
            if (!termsChecked) {
                showError('terms', 'You must accept the Terms of Service and Privacy Policy');
                isValid = false;
            }
            
            // If form is valid, submit it
            if (isValid) {
                try {
                    // Show loading state
                    const submitButton = registerForm.querySelector('button[type="submit"]');
                    const originalButtonText = submitButton.textContent;
                    submitButton.textContent = 'Creating Account...';
                    submitButton.disabled = true;
                    
                    // Call register API
                    const response = await register({
                        first_name: firstName,
                        last_name: lastName,
                        email: email,
                        password: password,
                        password2: password2,
                        user_type: userType
                    });
                    
                    // Show success message
                    const successMessage = document.createElement('div');
                    successMessage.className = 'success-message';
                    successMessage.textContent = 'Account created successfully! Redirecting to login...';
                    registerForm.prepend(successMessage);
                    
                    // Redirect to login page after 2 seconds
                    setTimeout(() => {
                        window.location.href = 'login.html';
                    }, 2000);
                    
                } catch (error) {
                    // Reset button state
                    submitButton.textContent = originalButtonText;
                    submitButton.disabled = false;
                    
                    // Show error messages
                    if (error.response && error.response.data) {
                        const errors = error.response.data;
                        
                        for (const field in errors) {
                            if (field === 'non_field_errors') {
                                // Show general error at the top of the form
                                const errorMessage = document.createElement('div');
                                errorMessage.className = 'error-message';
                                errorMessage.style.display = 'block';
                                errorMessage.textContent = errors[field][0];
                                registerForm.prepend(errorMessage);
                            } else {
                                // Show field-specific error
                                showError(field, errors[field][0]);
                            }
                        }
                    } else {
                        // Show general error
                        const errorMessage = document.createElement('div');
                        errorMessage.className = 'error-message';
                        errorMessage.style.display = 'block';
                        errorMessage.textContent = 'Registration failed. Please try again.';
                        registerForm.prepend(errorMessage);
                    }
                }
            }
        });
    }
    
    // Helper function to show error message
    function showError(fieldId, message) {
        const field = document.getElementById(fieldId);
        if (!field) return;
        
        const formGroup = field.closest('.form-group');
        formGroup.classList.add('error');
        
        const errorMessage = document.createElement('div');
        errorMessage.className = 'error-message';
        errorMessage.textContent = message;
        
        formGroup.appendChild(errorMessage);
    }
    
    // Check if user is already logged in
    const token = localStorage.getItem('token');
    if (token) {
        // Redirect to dashboard if already logged in
        window.location.href = 'dashboard.html';
    }
});