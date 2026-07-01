// Craftss - Front-end Interactions
document.addEventListener('DOMContentLoaded', () => {
    console.log('Craftss Web Application Initialized.');
    
    // Auto-dismiss alerts after 5 seconds if desired
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s ease-out';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });
});
