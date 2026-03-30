// ============================================================
// Teacher Manage Marks — full save/load/delete with pagination
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    const classDropdown   = document.getElementById('markClassId');
    const subjectDropdown = document.getElementById('markSubjectId');
    const loadBtn         = document.getElementById('loadStudentsBtn');
    const tableBody       = document.getElementById('teacherMarksTableBody');
    const editMarkModal   = new bootstrap.Modal(document.getElementById('editMarkModal'));

    
    let allRows   = [];
    let currentPage = 1;
    let activeClassId   = null;
    let activeSubjectId = null;

    // ---- Load assigned classes ----
    const loadClasses = async () => {
        try {
            const res = await fetch('/teacher/classes');
            const result = await res.json();
            if (!result.success) return;

            classDropdown.innerHTML = `<option value="">Select Class</option>` +
                result.data.map(c =>
                    `<option value="${c.id}">${c.class_name}</option>`
                ).join('');

            //  DO NOT auto-select class
            // removed: classDropdown.value = result.data[0].id;

            //  DO NOT auto-load subjects here
            subjectDropdown.innerHTML = `<option value="">Select Subject</option>`;

        } catch (e) {
            console.error(e);
        }
    };

    //  Load subjects when user selects class

    classDropdown.addEventListener('change', () => {
        if (classDropdown.value) {
            loadSubjects(classDropdown.value);
        } else {
            subjectDropdown.innerHTML = `<option value="">Select Subject</option>`;
        }
    });


    // ---- Load assigned Subjects ----

    const loadSubjects = async (classId) => {
        try {
            const res = await fetch(`/teacher/subjects/${classId}`);
            const result = await res.json();
            if (!result.success) return;

            subjectDropdown.innerHTML = `<option value="">Select Subject</option>` +
                result.data.map(s => `<option value="${s.id}">${s.subject_name}</option>`).join('');
        } catch (e) { console.error(e); }
    };

    // ---- Load students + marks ----
    const loadStudents = async () => {
        activeClassId   = classDropdown.value;
        activeSubjectId = subjectDropdown.value;

        if (!activeClassId || !activeSubjectId) {
            alert('Select class and subject');
            return;
        }

        tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-3">Loading...</td></tr>`;

        try {
            const [studRes, markRes] = await Promise.all([
                fetch(`/teacher/students/by-class-subject/${activeClassId}/${activeSubjectId}`),
                fetch(`/teacher/marks/by-class-subject?class_id=${activeClassId}&subject_id=${activeSubjectId}`)
            ]);

            const [studResult, markResult] = await Promise.all([studRes.json(), markRes.json()]);

            if (!studResult.success || !studResult.data.length) {
                tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-4">No students found</td></tr>`;
                renderPagination('marksPagination');
                return;
            }

            const marksMap = {};
            if (markResult.success) {
                markResult.data.forEach(m => {
                    marksMap[m.student_id] = { markId: m.mark_id, marks: m.marks };
                });
            }

            allRows = studResult.data.map(s => ({
                id: s.id,
                name: s.name,
                class_name: classDropdown.selectedOptions[0].text,
                subject_name: subjectDropdown.selectedOptions[0].text,
                markId: marksMap[s.id]?.markId || null,
                marks: marksMap[s.id]?.marks || null
            }));
            currentPage = 1;
            renderPage();

        } catch (e) {
            tableBody.innerHTML = `<tr><td colspan="6" class="text-center text-danger">Error loading data</td></tr>`;
        }
    };

    // ---- Pagination ----
    const totalPages = () => Math.max(1, Math.ceil(allRows.length / PAGE_SIZE));

    const renderPage = () => {
        const start = (currentPage - 1) * PAGE_SIZE;
        const slice = allRows.slice(start, start + PAGE_SIZE);

        if (!slice.length) {
            tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-4">No records</td></tr>`;
            renderPagination('marksPagination');
            return;
        }

        tableBody.innerHTML = slice.map((row, idx) => {

            const className = row.class_name || '-';
            const subjectName = row.subject_name || '-';

            const marksDisplay = row.marks !== null
                ? `<strong>${row.marks}</strong>`
                : `<span class="text-muted">Not entered</span>`;

            return `
                <tr>
                    <td>${start + idx + 1}</td>

                    <td><strong>${row.name}</strong></td>

                    <td>${className}</td>

                    <td>${subjectName}</td>

                    <td>${marksDisplay}</td>

                    <!--  ACTIONS COLUMN -->
                    <td>
                        <div class="d-flex gap-1">
                            <button class="btn-action btn-edit edit-mark-btn"
                                data-id="${row.id}"
                                data-name="${row.name}"
                                data-marks="${row.marks ?? ''}">
                                <i class="fa-solid fa-pen"></i>
                            </button>

                            ${row.marks !== null ? `
                            <button class="btn-action btn-delete delete-mark-btn"
                                data-id="${row.id}">
                                <i class="fa-solid fa-trash"></i>
                            </button>` : ''}
                        </div>
                    </td>
                </tr>
            `;
        }).join('');

        renderPagination('marksPagination');
    };

    const renderPagination = (containerId) => {
        const container = document.getElementById(containerId);
        if (!container) return;

        const tp = totalPages();

        let html = `<nav><ul class="pagination pagination-sm">`;

        html += `<li class="page-item ${currentPage===1?'disabled':''}">
                    <a class="page-link" href="#" data-page="${currentPage-1}">&laquo;</a>
                </li>`;

        for (let p = 1; p <= tp; p++) {
            html += `<li class="page-item ${p===currentPage?'active':''}">
                        <a class="page-link" href="#" data-page="${p}">${p}</a>
                    </li>`;
        }

        html += `<li class="page-item ${currentPage===tp?'disabled':''}">
                    <a class="page-link" href="#" data-page="${currentPage+1}">&raquo;</a>
                </li>`;

        html += `</ul></nav>`;

        container.innerHTML = html;

        container.querySelectorAll('[data-page]').forEach(a => {
            a.addEventListener('click', (e) => {
                e.preventDefault();
                const p = parseInt(a.dataset.page);
                if (p >= 1 && p <= tp) {
                    currentPage = p;
                    renderPage();
                }
            });
        });
    };

     // ---- refreshing table loading all  records  ----

    const refreshBtn = document.getElementById('refreshBtn');
    refreshBtn.addEventListener('click', () => {

        //  Reset dropdowns
        classDropdown.value = '';
        subjectDropdown.innerHTML = `<option value="">Select Subject</option>`;

        //  Reset state
        activeClassId = null;
        activeSubjectId = null;

        //  Load all data
        loadAllStudents();
    });


    // ---- Events ----
    tableBody.addEventListener('click', async (e) => {

        const editBtn   = e.target.closest('.edit-mark-btn');
        const deleteBtn = e.target.closest('.delete-mark-btn');

        if (editBtn) {
            document.getElementById('editMarkStudentId').value  = editBtn.dataset.id;
            document.getElementById('editMarkStudentName').textContent = editBtn.dataset.name;
            document.getElementById('editMarkValue').value      = editBtn.dataset.marks || '';
            editMarkModal.show();
        }

        if (deleteBtn) {
            if (!confirm("Delete this mark?")) return;

            const studentId = deleteBtn.dataset.id;

            try {
                const res = await fetch('/teacher/marks/delete-by-student', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        student_id: parseInt(studentId),
                        subject_id: parseInt(activeSubjectId)
                    })
                });

                const result = await res.json();

                if (result.success) {
                    const row = allRows.find(r => r.id == studentId);
                    if (row) row.marks = null;
                    renderPage();
                }

            } catch (e) {
                alert('Delete failed');
            }
        }
    });

    // ---- Save ----
    document.getElementById('saveEditMarkBtn').addEventListener('click', async () => {

        const studentId  = document.getElementById('editMarkStudentId').value;
        const marksValue = document.getElementById('editMarkValue').value.trim();

        if (!marksValue) {
            alert('Enter marks');
            return;
        }

        const fd = new FormData();
        fd.append('student_id', studentId);
        fd.append('subject_id', activeSubjectId);
        fd.append('marks', marksValue);

        try {
            const res = await fetch('/teacher/marks/save', {
                method: 'POST',
                body: fd
            });

            const result = await res.json();

            if (result.success) {
                editMarkModal.hide();
                const row = allRows.find(r => r.id == studentId);
                if (row) row.marks = parseFloat(marksValue);
                renderPage();
            }

        } catch (e) {
            alert('Save failed');
        }
    });

// loading students by default

    const loadAllStudents = async () => {

    tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-3">Loading...</td></tr>`;

    try {
        const res = await fetch('/teacher/students-marks/data');
        const result = await res.json();

        if (!result.success || !result.data.length) {
            tableBody.innerHTML = `<tr><td colspan="6">No students found</td></tr>`;
            return;
        }

        allRows = [];

        result.data.forEach(s => {

            //  if student has subjects
            if (s.marks && s.marks.length > 0) {

                s.marks.forEach(m => {
                    allRows.push({
                        id: s.id,
                        name: s.name,
                        class_name: s.class_name,
                        subject_name: m.subject_name,
                        marks: m.marks,
                        markId: m.mark_id || null
                    });
                });

            } else {
                //  if no marks yet → still show subjects? (optional)
                allRows.push({
                    id: s.id,
                    name: s.name,
                    class_name: s.class_name,
                    subject_name: '-',
                    marks: null
                });
            }
        });

        currentPage = 1;
        renderPage();

    } catch (e) {
        tableBody.innerHTML = `<tr><td colspan="6" class="text-danger">Error loading</td></tr>`;
    }
};

    classDropdown.addEventListener('change', () => {
        if (classDropdown.value) loadSubjects(classDropdown.value);
    });

    loadBtn.addEventListener('click', loadStudents);
    loadClasses();
    loadAllStudents(); //  NEW
});



