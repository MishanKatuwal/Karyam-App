document.addEventListener('DOMContentLoaded', function() {
    // Check if user is logged in
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    
    if (!token) {
        // Redirect to login page if not logged in
        window.location.href = 'login.html';
        return;
    }
    
    // Set user name and avatar
    const userNameElements = document.querySelectorAll('.user-name, #user-name');
    const userAvatarElements = document.querySelectorAll('.user-avatar');
    
    userNameElements.forEach(element => {
        element.textContent = user.first_name ? `${user.first_name} ${user.last_name}` : 'User';
    });
    
    userAvatarElements.forEach(element => {
        if (user.profile_picture) {
            element.src = user.profile_picture;
        }
    });
    
    // Show/hide elements based on user type
    const userType = user.user_type || 'client';
    
    if (userType === 'client') {
        document.querySelectorAll('.client-only').forEach(el => el.style.display = 'block');
        document.querySelectorAll('.freelancer-only').forEach(el => el.style.display = 'none');
    } else if (userType === 'freelancer') {
        document.querySelectorAll('.client-only').forEach(el => el.style.display = 'none');
        document.querySelectorAll('.freelancer-only').forEach(el => el.style.display = 'block');
    }
    
    // Mobile menu toggle
    const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
    const dashboardSidebar = document.querySelector('.dashboard-sidebar');
    
    if (mobileMenuToggle && dashboardSidebar) {
        mobileMenuToggle.addEventListener('click', function() {
            dashboardSidebar.classList.toggle('active');
        });
    }
    
    // Notification dropdown toggle
    const notificationBtn = document.querySelector('.notification-btn');
    const notificationDropdown = document.querySelector('.notification-dropdown');
    
    if (notificationBtn && notificationDropdown) {
        notificationBtn.addEventListener('click', function(e) {
            e.stopPropagation();
            notificationDropdown.style.display = notificationDropdown.style.display === 'block' ? 'none' : 'block';
        });
        
        // Close dropdown when clicking outside
        document.addEventListener('click', function(e) {
            if (!notificationDropdown.contains(e.target) && e.target !== notificationBtn) {
                notificationDropdown.style.display = 'none';
            }
        });
    }
    
    // Mark all notifications as read
    const markAllReadBtn = document.querySelector('.mark-all-read');
    
    if (markAllReadBtn) {
        markAllReadBtn.addEventListener('click', function() {
            document.querySelectorAll('.notification-item.unread').forEach(item => {
                item.classList.remove('unread');
            });
            
            // Update notification badge
            const notificationBadge = document.querySelector('.notification-badge');
            if (notificationBadge) {
                notificationBadge.style.display = 'none';
            }
        });
    }
    
    // User dropdown toggle
    const userMenuBtn = document.querySelector('.user-menu-btn');
    const userDropdown = document.querySelector('.user-dropdown');
    
    if (userMenuBtn && userDropdown) {
        userMenuBtn.addEventListener('click', function(e) {
            e.stopPropagation();
            userDropdown.style.display = userDropdown.style.display === 'block' ? 'none' : 'block';
        });
        
        // Close dropdown when clicking outside
        document.addEventListener('click', function(e) {
            if (!userDropdown.contains(e.target) && e.target !== userMenuBtn) {
                userDropdown.style.display = 'none';
            }
        });
    }
    
    // Logout functionality
    const logoutBtn = document.getElementById('logout-btn');
    
    if (logoutBtn) {
        logoutBtn.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Clear local storage
            localStorage.removeItem('token');
            localStorage.removeItem('refreshToken');
            localStorage.removeItem('user');
            
            // Redirect to login page
            window.location.href = 'login.html';
        });
    }
    
    // Fetch dashboard data from API
    async function fetchDashboardData() {
        try {
            // This would be replaced with actual API calls
            // For example:
            // const stats = await fetchStats();
            // const jobs = await fetchJobs();
            // const messages = await fetchMessages();
            
            // Then update the UI with the fetched data
            
        } catch (error) {
            console.error('Error fetching dashboard data:', error);
        }
    }
    
    // Call the function to fetch dashboard data
    fetchDashboardData();
});