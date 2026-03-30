document.addEventListener('DOMContentLoaded', () => {
    // Active nav link
    const currentPath = window.location.pathname;
    document.querySelectorAll('.navbar .nav-link').forEach(link => {
        try {
            if (new URL(link.href).pathname === currentPath) {
                document.querySelectorAll('.navbar .nav-link').forEach(l => l.classList.remove('active'));
                link.classList.add('active');
            }
        } catch(e) {}
    });

    // Contact form (only on contact page)
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            try {
                const res = await fetch('/contact/save', { method: 'POST', body: new FormData(e.target) });
                const data = await res.json();
                alert(data.message);
                if (data.success) e.target.reset();
            } catch(err) {
                alert('Failed to send message. Please try again.');
            }
        });
    }

    // Password eye toggles (common pages)
    document.querySelectorAll('.pw-toggle').forEach(btn => {
        btn.addEventListener('click', () => {
            const input = document.getElementById(btn.dataset.target);
            if (!input) return;
            const icon = btn.querySelector('i');
            if (input.type === 'password') {
                input.type = 'text';
                icon.className = 'fa-regular fa-eye-slash';
            } else {
                input.type = 'password';
                icon.className = 'fa-regular fa-eye';
            }
        });
    });
});
