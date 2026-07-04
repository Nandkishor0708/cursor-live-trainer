(function () {
    const form = document.getElementById('upload-form');
    const tableBody = document.querySelector('#documents-table tbody');
    const progressEl = document.getElementById('upload-progress');
    const progressBar = progressEl?.querySelector('.progress-bar');

    if (!form) return;

    form.addEventListener('submit', uploadDocument);
    document.getElementById('index-btn')?.addEventListener('click', indexPending);
    document.getElementById('reindex-btn')?.addEventListener('click', reindexAll);

    loadDocuments();

    function uploadDocument(e) {
        e.preventDefault();
        const fileInput = document.getElementById('document-file');
        const file = fileInput.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);
        const displayName = document.getElementById('display-name').value;
        const module = document.getElementById('module').value;
        const trainer = document.getElementById('trainer').value;
        if (displayName) formData.append('display_name', displayName);
        if (module) formData.append('module', module);
        if (trainer) formData.append('trainer', trainer);

        const xhr = new XMLHttpRequest();
        xhr.open('POST', '/upload-document');

        xhr.upload.addEventListener('progress', (ev) => {
            if (ev.lengthComputable) {
                progressEl.classList.remove('d-none');
                const pct = Math.round((ev.loaded / ev.total) * 100);
                progressBar.style.width = pct + '%';
                progressBar.textContent = pct + '%';
            }
        });

        xhr.addEventListener('load', () => {
            progressEl.classList.add('d-none');
            progressBar.style.width = '0%';
            if (xhr.status === 200) {
                form.reset();
                loadDocuments();
                alert('Transcript uploaded successfully!');
            } else {
                alert('Upload failed: ' + xhr.responseText);
            }
        });

        xhr.send(formData);
    }

    async function loadDocuments() {
        const res = await fetch('/documents');
        const documents = await res.json();
        tableBody.innerHTML = documents.map(d => `
            <tr>
                <td>${escapeHtml(d.display_name)}</td>
                <td>${escapeHtml(d.module || '-')}</td>
                <td>${escapeHtml(d.trainer || '-')}</td>
                <td><span class="badge bg-${statusColor(d.status)}">${d.status}</span></td>
                <td>${d.indexed_at ? new Date(d.indexed_at).toLocaleString() : '-'}</td>
                <td>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteDocument('${d.id}')">
                        <i class="bi bi-trash"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    }

    async function indexPending() {
        const btn = document.getElementById('index-btn');
        btn.disabled = true;
        try {
            const res = await fetch('/index-documents', { method: 'POST' });
            const data = await res.json();
            alert(data.message);
            loadDocuments();
        } finally {
            btn.disabled = false;
        }
    }

    async function reindexAll() {
        if (!confirm('Reindex all transcripts? This may take a while.')) return;
        const btn = document.getElementById('reindex-btn');
        btn.disabled = true;
        try {
            const res = await fetch('/reindex', { method: 'POST' });
            const data = await res.json();
            alert(data.message);
            loadDocuments();
        } finally {
            btn.disabled = false;
        }
    }

    window.deleteDocument = async function (id) {
        if (!confirm('Delete this transcript and its indexed content?')) return;
        await fetch(`/documents/${id}`, { method: 'DELETE' });
        loadDocuments();
    };

    function statusColor(status) {
        const map = { indexed: 'success', pending: 'warning', failed: 'danger', parsing: 'info', indexing: 'info' };
        return map[status] || 'secondary';
    }

    function escapeHtml(text) {
        const d = document.createElement('div');
        d.textContent = text;
        return d.innerHTML;
    }
})();
