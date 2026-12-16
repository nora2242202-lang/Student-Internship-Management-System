if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
 const observer = new IntersectionObserver(entries => entries.forEach(entry => {if(entry.isIntersecting){entry.target.classList.add('reveal');observer.unobserve(entry.target);}}), {threshold:0.12});
 document.querySelectorAll('.hero-content,.bento article,.internship-card,.form-container').forEach(el=>observer.observe(el));
}

// Academic hierarchy: only show choices belonging to the selected parent.
(() => {
 const university = document.getElementById('university_id');
 const college = document.getElementById('college_id');
 const department = document.getElementById('department_id');
 if (!university || !college || !department) return;
 const collegeOptions = Array.from(college.options).slice(1);
 const departmentOptions = Array.from(department.options).slice(1);
 function filter(select, options, key, parent) {
   select.options.length = 1;
   options.filter(option => option.dataset[key] === parent && parent !== '')
     .forEach(option => select.appendChild(option));
   select.value = '';
   select.disabled = !parent || select.options.length === 1;
 }
 function updateDepartments() {
   filter(department, departmentOptions, 'college', college.value);
 }
 function updateColleges() {
   filter(college, collegeOptions, 'university', university.value);
   updateDepartments();
 }
 university.addEventListener('change', updateColleges);
 college.addEventListener('change', updateDepartments);
 updateColleges();
})();
