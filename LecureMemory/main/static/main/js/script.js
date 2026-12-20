/* ==========================================
   LectureMemory - JavaScript
========================================== */

(function () {

    'use strict';


    /* ==========================================
       Confirmation Dialogs
    ========================================== */

    function initConfirmations() {

        document.addEventListener('submit', function (event) {

            const form = event.target;

            if (!form.matches('form[data-confirm]')) {
                return;
            }

            if (!window.confirm(form.dataset.confirm)) {
                event.preventDefault();
            }

        });

    }


    /* ==========================================
       Profile Avatar
    ========================================== */

    function initAvatarPreview() {

        const input = document.getElementById('avatar-input');

        const preview =
            document.getElementById('profile-avatar-preview') ||
            document.getElementById('avatar-preview');

        const saveButton = document.getElementById('avatar-save');

        if (!input || !preview) {
            return;
        }

        const originalContent = Array.from(
            preview.childNodes,
            node => node.cloneNode(true)
        );

        const allowedTypes = [
            'image/jpeg',
            'image/png',
            'image/webp'
        ];

        let previewUrl = null;


        // Reset Avatar Preview

        function resetPreview() {

            if (previewUrl) {

                URL.revokeObjectURL(previewUrl);

                previewUrl = null;

            }

            preview.replaceChildren(
                ...originalContent.map(node => node.cloneNode(true))
            );

            if (saveButton) {

                saveButton.hidden = true;

            }

        }


        // Preview Selected Image

        input.addEventListener('change', function () {

            const file = this.files[0];

            if (!file) {

                resetPreview();

                return;

            }

            if (!allowedTypes.includes(file.type)) {

                alert('Please select a JPG, PNG or WEBP image.');

                this.value = '';

                resetPreview();

                return;

            }

            if (file.size > 5 * 1024 * 1024) {

                alert('Image size must not exceed 5 MB.');

                this.value = '';

                resetPreview();

                return;

            }

            if (previewUrl) {

                URL.revokeObjectURL(previewUrl);

            }

            previewUrl = URL.createObjectURL(file);

            const image = document.createElement('img');

            image.src = previewUrl;

            image.alt = 'Profile picture preview';

            preview.replaceChildren(image);

            if (saveButton) {

                saveButton.hidden = false;

            }

        });

    }


    /* ==========================================
       AI Quizzes
    ========================================== */

    function initQuiz() {

        const slides = Array.from(
            document.querySelectorAll('.quiz-question-slide')
        );

        const form = document.getElementById('quiz-form');

        if (!form || !slides.length) {
            return;
        }

        let currentIndex = 0;

        const previousBtn =
            document.getElementById('previous-btn');

        const nextBtn =
            document.getElementById('next-btn');

        const submitBtn =
            document.getElementById('submit-btn');

        const currentNumber =
            document.getElementById('current-number');

        const progressFill =
            document.getElementById('quiz-progress-fill');

        const answerCounter =
            document.getElementById('answer-counter');

        if (![
            previousBtn,
            nextBtn,
            submitBtn,
            currentNumber,
            progressFill,
            answerCounter
        ].every(Boolean)) {

            return;

        }


        // Update Quiz Interface

        function updateQuiz() {

            slides.forEach((slide, index) => {

                slide.classList.toggle(
                    'active',
                    index === currentIndex
                );

            });

            const current = currentIndex + 1;

            currentNumber.textContent = current;

            progressFill.style.width =
                (current / slides.length * 100) + '%';

            previousBtn.disabled = currentIndex === 0;

            nextBtn.hidden =
                currentIndex === slides.length - 1;

            submitBtn.hidden =
                currentIndex !== slides.length - 1;

            const answered = document.querySelectorAll(
                '#quiz-form input[type="radio"]:checked'
            ).length;

            answerCounter.textContent =
                answered + ' of ' + slides.length + ' answered';

        }


        // Previous Question

        previousBtn.addEventListener('click', function () {

            if (currentIndex > 0) {

                currentIndex--;

                updateQuiz();

            }

        });


        // Next Question

        nextBtn.addEventListener('click', function () {

            const currentSlide = slides[currentIndex];

            const selected = currentSlide.querySelector(
                'input[type="radio"]:checked'
            );

            if (!selected) {

                alert('Please select an answer before continuing.');

                return;

            }

            if (currentIndex < slides.length - 1) {

                currentIndex++;

                updateQuiz();

            }

        });


        // Update Answer Counter

        document.querySelectorAll(
            '#quiz-form input[type="radio"]'
        ).forEach(input => {

            input.addEventListener('change', updateQuiz);

        });


        // Submit Quiz

        form.addEventListener('submit', function (event) {

            const answered = document.querySelectorAll(
                '#quiz-form input[type="radio"]:checked'
            ).length;

            if (answered !== slides.length) {

                event.preventDefault();

                alert('Please answer all questions before submitting.');

                return;

            }

            if (!confirm('Are you sure you want to submit your quiz?')) {

                event.preventDefault();

                return;

            }

            submitBtn.disabled = true;

            submitBtn.textContent = 'Submitting...';

        });

        updateQuiz();

    }


    /* ==========================================
       AI Processing
    ========================================== */

    function initProcessing() {

        const overview = document.querySelector(
            '[data-processing-status-url]'
        );

        if (!overview) {
            return;
        }

        const initialStatus =
            overview.dataset.processingStatus;

        const initialProgress =
            Number(overview.dataset.processingProgress);

        const statusUrl =
            overview.dataset.processingStatusUrl;

        const activeStatuses = [

            'extracting',
            'transcribing',
            'analyzing',
            'generating'

        ];

        const statusElement =
            document.getElementById('processing-progress');

        const progressBar =
            document.getElementById('processing-progress-bar');

        const messageElement =
            document.getElementById('processing-message');

        const statusBadge =
            document.getElementById('processing-status-badge');

        if (!statusUrl || ![
            statusElement,
            progressBar,
            messageElement,
            statusBadge
        ].every(Boolean)) {

            return;

        }

        const stageMessages = {

            extracting: 'Extracting lecture PDF content...',

            transcribing: 'Converting video audio into text...',

            analyzing: 'AI is analyzing your lecture...',

            generating: 'Generating your enhanced PDF...',

            completed: 'Processing completed successfully!',

            failed: 'Processing failed. Please check the error message.',

            pending: 'Your lecture is waiting to be processed.'

        };


        // Update Status Badge

        function updateStatusBadge(status) {

            const labels = {

                completed: ['bi-check-circle-fill', 'Completed'],

                failed: ['bi-exclamation-circle', 'Failed'],

                pending: ['bi-clock', 'Pending'],

                extracting: ['bi-arrow-repeat', 'Extracting'],

                transcribing: ['bi-arrow-repeat', 'Transcribing'],

                analyzing: ['bi-arrow-repeat', 'Analyzing'],

                generating: ['bi-arrow-repeat', 'Generating']

            };

            const info = labels[status] ||
                ['bi-arrow-repeat', 'Processing'];

            statusBadge.className =
                'lm-status lm-status--' +
                (labels[status] ? status : 'processing');

            const icon = document.createElement('i');

            icon.className = 'bi ' + info[0];

            statusBadge.replaceChildren(
                icon,
                document.createTextNode(' ' + info[1])
            );

        }


        // Update Processing Stages

        function updateStages(status, progress) {

            let currentIndex = activeStatuses.indexOf(status);

            if (status === 'failed') {

                if (progress >= 75) {

                    currentIndex = 3;

                } else if (progress >= 50) {

                    currentIndex = 2;

                } else if (progress >= 25) {

                    currentIndex = 1;

                } else {

                    currentIndex = 0;

                }

            }

            activeStatuses.forEach(function (stage, index) {

                const element =
                    document.getElementById('stage-' + stage);

                if (!element) {
                    return;
                }

                const icon =
                    element.querySelector('.detail-stage-icon i');

                const state =
                    element.querySelector('.stage-state');

                element.classList.remove(
                    'active',
                    'completed',
                    'skipped',
                    'failed'
                );

                icon.className = 'bi ' + element.dataset.icon;

                if (element.dataset.skipped === 'true') {

                    element.classList.add('skipped');

                    state.textContent = 'Skipped - No file uploaded';

                } else if (
                    status === 'completed' ||
                    (currentIndex >= 0 && index < currentIndex)
                ) {

                    element.classList.add('completed');

                    state.textContent = 'Completed';

                } else if (
                    status === 'failed' &&
                    index === currentIndex
                ) {

                    element.classList.add('failed');

                    state.textContent = 'Failed';

                } else if (
                    activeStatuses.includes(status) &&
                    index === currentIndex
                ) {

                    element.classList.add('active');

                    state.textContent = 'In Progress';

                } else {

                    state.textContent = 'Waiting';

                }

            });

            updateStatusBadge(status);

        }


        // Fetch Processing Progress

        async function updateProcessingStatus() {

            try {

                const response = await fetch(statusUrl, {

                    method: 'GET',

                    cache: 'no-store',

                    headers: {

                        'Accept': 'application/json'

                    }

                });

                if (!response.ok || response.redirected) {

                    throw new Error(
                        'Could not fetch processing status.'
                    );

                }

                const data = await response.json();

                const progress = Number(data.progress) || 0;

                statusElement.textContent = progress;

                progressBar.value = progress;

                updateStages(data.status, progress);

                messageElement.textContent =
                    stageMessages[data.status] ||
                    'Processing your lecture...';

                if (data.is_finished) {

                    setTimeout(function () {

                        window.location.reload();

                    }, 800);

                    return;

                }

            } catch (error) {

                console.error('Processing status error:', error);

                messageElement.textContent =
                    'Could not update status. Retrying...';

            }

            setTimeout(updateProcessingStatus, 2000);

        }


        // Initialize Processing

        updateStages(initialStatus, initialProgress);

        if (activeStatuses.includes(initialStatus)) {

            updateProcessingStatus();

        }

    }


    /* ==========================================
       Term Match Game
    ========================================== */

    function initTermMatch() {

        const stage = document.getElementById('term-match-stage');

        if (!stage) {
            return;
        }

        let submitting = false;


        // Wait

        function wait(ms) {

            return new Promise(
                resolve => setTimeout(resolve, ms)
            );

        }


        // Feedback

        function showFeedback(message, color) {

            const feedback =
                document.getElementById('term-match-feedback');

            if (feedback) {

                feedback.textContent = message;

                feedback.className =
                    `mb-4 fw-semibold text-${color}`;

            }

        }


        // Highlight Selected Cards

        function highlightSelection(form, correct) {

            const selected = form.querySelectorAll(
                'input[type="radio"]:checked'
            );

            const color = correct ? 'success' : 'danger';

            selected.forEach(input => {

                const label = input.nextElementSibling;

                if (label) {

                    label.classList.remove('btn-outline-primary');

                    label.classList.add(
                        `btn-${color}`,
                        `bg-${color}`,
                        `border-${color}`,
                        'text-white',
                        'opacity-100'
                    );

                }

            });

        }


        // Automatic Matching

        stage.addEventListener('change', function (event) {

            const form = event.target.closest('#term-match-form');

            if (!form || submitting) {
                return;
            }

            const term = form.querySelector(
                '[name="term_id"]:checked'
            );

            const definition = form.querySelector(
                '[name="definition_id"]:checked'
            );

            if (term && definition) {

                form.requestSubmit();

            }

        });


        // Submit Without Reloading

        stage.addEventListener('submit', async function (event) {

            const form = event.target;

            if (form.id !== 'term-match-form') {
                return;
            }

            event.preventDefault();

            if (submitting) {
                return;
            }

            submitting = true;

            const formData = new FormData(form);

            const oldCorrect = Number(stage.dataset.correct);

            const oldAttempts = Number(stage.dataset.attempts);

            const controls = form.querySelectorAll(
                'input[type="radio"], button'
            );

            controls.forEach(control => control.disabled = true);

            try {

                const response = await fetch(form.action, {

                    method: 'POST',

                    body: formData,

                    credentials: 'same-origin'

                });

                if (!response.ok) {

                    throw new Error('Request failed');

                }

                const resultUrl = new URL(
                    stage.dataset.resultUrl,
                    window.location.origin
                );


                // Challenge Completed

                if (response.url === resultUrl.href) {

                    highlightSelection(form, true);

                    showFeedback(
                        '✓ Challenge completed!',
                        'success'
                    );

                    await wait(2000);

                    window.location.assign(resultUrl.href);

                    return;

                }


                // Read Updated Game

                const html = await response.text();

                const documentData = new DOMParser().parseFromString(
                    html,
                    'text/html'
                );

                const newStage =
                    documentData.getElementById('term-match-stage');

                if (!newStage) {

                    throw new Error('Challenge unavailable');

                }

                const newCorrect = Number(newStage.dataset.correct);

                const newAttempts = Number(newStage.dataset.attempts);

                const correct = newCorrect > oldCorrect;

                let message = 'Please try again.';

                let color = 'warning';


                // Correct Answer

                if (correct) {

                    highlightSelection(form, true);

                    message = '✓ Correct match! Well done.';

                    color = 'success';

                }


                // Incorrect Answer

                else if (newAttempts > oldAttempts) {

                    highlightSelection(form, false);

                    message = '✕ Incorrect match. Try again!';

                    color = 'danger';

                }

                showFeedback(message, color);

                await wait(2000);


                // Update Game and Preserve Scroll

                const scrollPosition = window.scrollY;

                stage.style.minHeight = `${stage.offsetHeight}px`;

                stage.innerHTML = newStage.innerHTML;

                stage.dataset.correct = newStage.dataset.correct;

                stage.dataset.attempts = newStage.dataset.attempts;

                showFeedback(message, color);

                window.scrollTo({

                    top: scrollPosition,

                    behavior: 'instant'

                });

            } catch (error) {

                showFeedback(
                    'Unable to check the answer. Please refresh and try again.',
                    'danger'
                );

            } finally {

                submitting = false;

                controls.forEach(control => control.disabled = false);

            }

        });

    }


    /* ==========================================
       Initialize Application
    ========================================== */

    function init() {

        initConfirmations();

        initAvatarPreview();

        initQuiz();

        initProcessing();

        initTermMatch();

    }

    if (document.readyState === 'loading') {

        document.addEventListener(
            'DOMContentLoaded',
            init,
            { once: true }
        );

    } else {

        init();

    }

})();