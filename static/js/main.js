document.addEventListener('DOMContentLoaded', () => {
    console.log('Portfolio scripts initialized successfully.');

    // 1. Staggered Entrance Animation for Project Cards
    const cards = document.querySelectorAll('#projects .bg-white');
    cards.forEach((card, index) => {
        // Add our custom CSS class
        card.classList.add('fade-in-up');
        // Stagger the animation start time for each successive card
        card.style.animationDelay = `${index * 0.15}s`;
    });

    // 2. Dynamic Back-to-Top Button
    const backToTopBtn = document.createElement('button');
    backToTopBtn.innerHTML = '&#8593;'; // Up Arrow icon
    backToTopBtn.className = 'fixed bottom-6 right-6 bg-blue-600 text-white w-10 h-10 rounded-full shadow-lg flex items-center justify-center font-bold opacity-0 transition-opacity duration-300 cursor-pointer hidden z-50 hover:bg-blue-700';
    document.body.appendChild(backToTopBtn);

    // Show button when user scrolls past 400px
    window.addEventListener('scroll', () => {
        if (window.scrollY > 400) {
            backToTopBtn.classList.remove('hidden');
            // Allow layout transition to register, then change opacity
            setTimeout(() => backToTopBtn.classList.add('opacity-100'), 10);
        } else {
            backToTopBtn.classList.remove('opacity-100');
            // Hide completely after opacity transition finishes
            setTimeout(() => {
                if(!backToTopBtn.classList.contains('opacity-100')) {
                    backToTopBtn.classList.add('hidden');
                }
            }, 300);
        }
    });

    // Smooth scroll back to top when clicked
    backToTopBtn.addEventListener('click', () => {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
});