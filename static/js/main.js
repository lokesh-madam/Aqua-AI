// Landing Page Logic
window.addEventListener('load', function () {
    const landingPage = document.getElementById('landing-page');
    // Check if we're on a page that should show landing animation
    const currentPath = window.location.pathname;
    const authPages = ['/login', '/signup'];

    // Don't show landing page on auth pages
    if (authPages.includes(currentPath)) {
        if (landingPage) {
            landingPage.style.display = 'none';
            landingPage.classList.add('hidden');
        }
        return;
    }

    // Check if landing page has already been shown in this session
    if (sessionStorage.getItem('landingShown')) {
        if (landingPage) {
            landingPage.style.display = 'none';
            landingPage.classList.add('hidden');
        }
    } else if (landingPage) {
        // First time in session, show animation then redirect to login
        setTimeout(function () {
            landingPage.classList.add('hidden');
            sessionStorage.setItem('landingShown', 'true');
            // Redirect to login page after animation
            window.location.href = '/login';
        }, 3500);
    }
});

// Standard form submission is used now for navigation to result page.
// Removed AJAX event listeners.

// Drag and drop file upload
const uploadArea = document.querySelector('.upload-area');
if (uploadArea) {
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, () => {
            uploadArea.style.borderColor = 'var(--primary-color)';
            uploadArea.style.background = 'rgba(10, 132, 255, 0.1)';
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, () => {
            uploadArea.style.borderColor = 'rgba(255, 255, 255, 0.2)';
            uploadArea.style.background = 'rgba(28, 28, 30, 0.4)';
        }, false);
    });

    uploadArea.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            document.getElementById('csvFile').files = files;
        }
    }, false);
}

// Ocean Waves Animation
const initOceanWaves = () => {
    const container = document.getElementById('background-canvas');
    if (!container) return;

    const canvas = document.createElement('canvas');
    container.appendChild(canvas);
    const ctx = canvas.getContext('2d');

    let width, height;
    let waves = [];

    const resize = () => {
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = width;
        canvas.height = height;
        initWaves();
    };

    const initWaves = () => {
        waves = [];
        const waveCount = 5;
        for (let i = 0; i < waveCount; i++) {
            waves.push({
                y: height / 2 + (i * 40),
                length: 0.003 + (i * 0.001),
                amplitude: 60 + (i * 20),
                frequency: 0.002 + (i * 0.001),
                offset: Math.random() * Math.PI * 2,
                // Apple dark mode subtle grays with hint of blue
                color: `rgba(28, 28, 30, ${0.15 + (i * 0.08)})`
            });
        }
    };

    const animate = () => {
        ctx.clearRect(0, 0, width, height);

        // Draw each wave
        waves.forEach(wave => {
            ctx.beginPath();
            ctx.moveTo(0, height);
            ctx.lineTo(0, wave.y);

            for (let x = 0; x <= width; x++) {
                const y = wave.y + Math.sin(x * wave.length + wave.offset) * wave.amplitude;
                ctx.lineTo(x, y);
            }

            ctx.lineTo(width, height);
            ctx.lineTo(0, height);
            ctx.fillStyle = wave.color;
            ctx.fill();

            wave.offset += wave.frequency;
        });

        requestAnimationFrame(animate);
    };

    window.addEventListener('resize', resize);
    resize();
    animate();
};

initOceanWaves();
