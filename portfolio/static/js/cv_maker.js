// This file supplements the inline script in create.html
// Additional functionality can be added here if needed

document.addEventListener('DOMContentLoaded', function() {
    // Date input formatting and validation
    const dateInputs = document.querySelectorAll('input[type="date"]');

    dateInputs.forEach(input => {
        // Set default format for date inputs
        input.addEventListener('blur', function() {
            if (this.value) {
                const date = new Date(this.value);
                if (!isNaN(date.getTime())) {
                    const year = date.getFullYear();
                    let month = date.getMonth() + 1;
                    month = month < 10 ? '0' + month : month;
                    const formattedDate = `${year}-${month}`;
                    this.value = formattedDate;
                }
            }
        });
    });

    // Skill level visualization
    const skillLevelInputs = document.querySelectorAll('input[name$="-level"]');

    skillLevelInputs.forEach(input => {
        // Create level visualization on load
        createLevelVisualization(input);

        // Update visualization on change
        input.addEventListener('change', function() {
            createLevelVisualization(this);
        });
    });

    function createLevelVisualization(input) {
        // Remove existing visualization if any
        const parent = input.parentNode;
        const existingViz = parent.querySelector('.skill-level-viz');
        if (existingViz) {
            existingViz.remove();
        }

        // Create new visualization
        const level = parseInt(input.value) || 0;
        if (level > 0) {
            const viz = document.createElement('div');
            viz.className = 'skill-level-viz';
            viz.style.display = 'flex';
            viz.style.marginTop = '5px';
            viz.style.gap = '3px';

            for (let i = 1; i <= 5; i++) {
                const dot = document.createElement('div');
                dot.style.width = '12px';
                dot.style.height = '12px';
                dot.style.borderRadius = '50%';
                dot.style.backgroundColor = i <= level ? '#4a6fdc' : '#eee';
                viz.appendChild(dot);
            }

            input.parentNode.appendChild(viz);
        }
    }

    // Form validation
    const cvForm = document.getElementById('cv-form');

    if (cvForm) {
        cvForm.addEventListener('submit', function(e) {
            // Get all required fields in the active section
            const activeSection = document.querySelector('.form-section.active');
            const requiredFields = activeSection.querySelectorAll('input[required], textarea[required], select[required]');
            let valid = true;

            requiredFields.forEach(field => {
                if (!field.value) {
                    // Mark field as invalid
                    field.classList.add('invalid');

                    // Create error message if doesn't exist
                    let errorMsg = field.parentNode.querySelector('.form-error');
                    if (!errorMsg) {
                        errorMsg = document.createElement('div');
                        errorMsg.className = 'form-error';
                        errorMsg.textContent = 'This field is required';
                        field.parentNode.appendChild(errorMsg);
                    }

                    valid = false;
                } else {
                    // Remove invalid class and error message
                    field.classList.remove('invalid');
                    const errorMsg = field.parentNode.querySelector('.form-error');
                    if (errorMsg) {
                        errorMsg.remove();
                    }
                }
            });

            if (!valid) {
                e.preventDefault();
                // Scroll to first invalid field
                const firstInvalid = activeSection.querySelector('.invalid');
                if (firstInvalid) {
                    firstInvalid.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        });
    }
});
