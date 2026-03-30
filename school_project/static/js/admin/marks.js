// ============================================================
// Admin Manage Marks — async/await/fetch
// Loads students for selected class, shows existing marks,
// edit via modal, delete via /marks/delete-by-student
// Pagination: 5 per page
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    const classDropdown   = document.getElementById('markClassId');
    const subjectDropdown = document.getElementById('markSubjectId');
    const loadBtn         = document.getElementById('loadStudentsBtn');
    const tableBody       = document.getElementById('marksTableBody');
    if (!classDropdown || !subjectDropdown || !loadBtn || !tableBody) return;

    const editMarkModal = new bootstrap.Modal(document.getElementById('editMarkModal'));

    
    let allRows    = [];  // {id, name, marks} — built after fetch
    let currentPage = 1;
    let activeClassId   = null;
    let activeSubjectId = null;

    // ---- Class dropdown ----
    const loadClasses = async () => {
        try {
            const res = await fetch('/admin/classes/data');
            const result = await res.json();
            if (!result.success) return;
            classDropdown.innerHTML = `<option value="">Select Class</option>` +
                result.data.map(c => `<option value="${c.id}">${c.class_name}</option>`).join('');
        } catch (e) { console.error(e); }
    };

    // ---- Subject dropdown ----
    const loadSubjectDropdown = async () => {
        try {
            const res = await fetch('/admin/subjects/data');
            const result = await res.json();
            if (!result.success) return;
            subjectDropdown.innerHTML = `<option value="">Select Subject</option>` +
                result.data.map(s => `<option value="${s.id}">${s.subject_name}</option>`).join('');
        } catch (e) { console.error(e); }
    };

    // ---- Load students + existing marks for class/subject ----
    const loadStudents = async () => {
        activeClassId   = classDropdown.value;
        activeSubjectId = subjectDropdown.value;
        if (!activeClassId || !activeSubjectId) { alert('Please select class and subject'); return; }

        tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-3" style="color:var(--muted)"><i class="fa-solid fa-spinner fa-spin me-2"></i>Loading...</td></tr>`;

        try {
            // Fetch students in class AND existing marks in parallel (raw SQL endpoints)
            const [studRes, markRes] = await Promise.all([
                fetch(`/admin/students/by-class/${activeClassId}`),
                fetch(`/admin/marks/by-class-subject?class_id=${activeClassId}&subject_id=${activeSubjectId}`)
            ]);
            const [studResult, markResult] = await Promise.all([studRes.json(), markRes.json()]);

            if (!studResult.success || !studResult.data.length) {
                tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-4" style="color:var(--muted)">No students in this class</td></tr>`;
                renderPagination('marksPagination');
                return;
            }

            // Build marks lookup {student_id → {markId, marks}}
            const marksMap = {};
            if (markResult.success) {
                markResult.data.forEach(m => {
                    marksMap[m.student_id] = { markId: m.mark_id, marks: m.marks };
                });
            }

            // Merge students with their marks
            allRows = studResult.data.map(s => ({
                id:     s.id,
                name:   s.name,
                markId: marksMap[s.id] ? marksMap[s.id].markId : null,
                marks:  marksMap[s.id] !== undefined ? marksMap[s.id].marks : null
            }));

            currentPage = 1;
            renderPage();

        } catch (e) {
            console.error(e);
            tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-4 text-danger">Error loading data</td></tr>`;
        }
    };

    // ---- Pagination helpers ----
    const totalPages = () => Math.max(1, Math.ceil(allRows.length / PAGE_SIZE));

    const renderPage = () => {
        const start = (currentPage - 1) * PAGE_SIZE;
        const slice = allRows.slice(start, start + PAGE_SIZE);

        if (!slice.length) {
            tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-4" style="color:var(--muted)">No records</td></tr>`;
            renderPagination('marksPagination');
            return;
        }

        const className   = classDropdown.selectedOptions[0].text;
        const subjectName = subjectDropdown.selectedOptions[0].text;

        tableBody.innerHTML = slice.map((row, idx) => {
            const marksDisplay = row.marks !== null
                ? `<strong style="color:var(--navy)">${row.marks}</strong>`
                : `<span class="text-muted fst-italic">Not entered</span>`;
            return `
                <tr>
                    <td>${start + idx + 1}</td>
                    <td><strong>${row.name}</strong></td>
                    <td>${className}</td>
                    <td>${subjectName}</td>
                    <td class="marks-cell-${row.id}">${marksDisplay}</td>
                    <td>
                        <div class="d-flex gap-1">
                            <button class="btn-action btn-edit edit-mark-btn"
                                data-id="${row.id}" data-name="${row.name}"
                                data-marks="${row.marks !== null ? row.marks : ''}">
                                <i class="fa-solid fa-pen"></i> ${row.marks !== null ? 'Edit' : 'Add'}
                            </button>
                            ${row.marks !== null ? `
                            <button class="btn-action btn-delete delete-mark-btn" data-id="${row.id}">
                                <i class="fa-solid fa-trash"></i> Delete
                            </button>` : ''}
                        </div>
                    </td>
                </tr>`;
        }).join('');

        renderPagination('marksPagination');
    };

    const renderPagination = (containerId) => {
        const container = document.getElementById(containerId);
        if (!container) return;
        const tp = totalPages();
        // always show pagination
        let html = `<nav><ul class="pagination pagination-sm mb-0 flex-wrap">`;
        html += `<li class="page-item ${currentPage===1?'disabled':''}"><a class="page-link" href="#" data-page="${currentPage-1}">&laquo;</a></li>`;
        for (let p = 1; p <= tp; p++) {
            html += `<li class="page-item ${p===currentPage?'active':''}"><a class="page-link" href="#" data-page="${p}">${p}</a></li>`;
        }
        html += `<li class="page-item ${currentPage===tp?'disabled':''}"><a class="page-link" href="#" data-page="${currentPage+1}">&raquo;</a></li></ul></nav>`;
        container.innerHTML = html;
        container.querySelectorAll('[data-page]').forEach(a => {
            a.addEventListener('click', (e) => {
                e.preventDefault();
                const p = parseInt(a.dataset.page);
                if (p >= 1 && p <= tp) { currentPage = p; renderPage(); }
            });
        });
    };

    // ---- Table button events ----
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
            if (!confirm('Delete this mark?')) return;
            const studentId = deleteBtn.dataset.id;
            try {
                const res = await fetch('/admin/marks/delete-by-student', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        student_id: parseInt(studentId),
                        subject_id: parseInt(activeSubjectId)
                    })
                });
                const result = await res.json();
                if (result.success) {
                    const row = allRows.find(r => String(r.id) === String(studentId));
                    if (row) { row.marks = null; row.markId = null; }
                    renderPage();
                }
                alert(result.message);
            } catch (err) { alert('Error deleting mark'); }
        }
    });

    // ---- Save mark from modal ----
    document.getElementById('saveEditMarkBtn').addEventListener('click', async () => {
        const studentId  = document.getElementById('editMarkStudentId').value;
        const marksValue = document.getElementById('editMarkValue').value.trim();
        if (!marksValue) { alert('Enter marks value'); return; }
        if (isNaN(parseFloat(marksValue))) { alert('Marks must be a valid number'); return; }

        const fd = new FormData();
        fd.append('student_id', studentId);
        fd.append('subject_id', activeSubjectId);
        fd.append('marks', marksValue);

        try {
            const res = await fetch('/admin/marks/save', { method: 'POST', body: fd });
            const result = await res.json();
            if (result.success) {
                editMarkModal.hide();
                const row = allRows.find(r => String(r.id) === String(studentId));
                if (row) { row.marks = parseFloat(marksValue); }
                renderPage();
            }
            alert(result.message);
        } catch (e) { alert('Error saving marks'); }
    });

    loadBtn.addEventListener('click', loadStudents);
    loadClasses();
    loadSubjectDropdown();
});
