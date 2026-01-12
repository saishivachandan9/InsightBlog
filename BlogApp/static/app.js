async function api(path, opts={}){
  const res = await fetch(path, opts);
  if(!res.ok) throw new Error(`API error ${res.status}`);
  return res.json().catch(()=>null);
}

async function loadPosts(){
  const list = document.getElementById('postsList');
  list.innerText = 'Loading...';
  try{
    const posts = await api('/blogs');
    if(!posts || posts.length===0){
      list.innerHTML = '<p>No posts yet.</p>';
      return;
    }
    list.innerHTML = '';
    posts.forEach((p,i)=>{
      const el = document.createElement('div');
      el.className = 'post';
      el.innerHTML = `
        <div class="meta">#${i} - ${p.title || 'Untitled'}</div>
        <div class="content">${(p.content||'').replace(/\n/g,'<br/>')}</div>
        <div class="post-actions">
          <button data-action="edit" data-index="${i}">Edit</button>
          <button data-action="delete" data-index="${i}">Delete</button>
        </div>
      `;
      list.appendChild(el);
    });
  }catch(err){
    list.innerText = 'Failed to load posts: '+err.message;
  }
}

async function addPost(e){
  e.preventDefault();
  const title = document.getElementById('title').value.trim();
  const content = document.getElementById('content').value.trim();
  if(!title && !content) return;
  try{
    await api('/blogs', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title,content})});
    document.getElementById('addForm').reset();
    loadPosts();
  }catch(err){
    alert('Failed to add post: '+err.message);
  }
}

async function onListClick(e){
  const btn = e.target.closest('button');
  if(!btn) return;
  const action = btn.getAttribute('data-action');
  const idx = Number(btn.getAttribute('data-index'));
  if(action==='delete'){
    if(!confirm('Delete post #'+idx+'?')) return;
    await api('/blogs/'+idx, {method:'DELETE'});
    loadPosts();
  }else if(action==='edit'){
    const title = prompt('New title');
    if(title===null) return;
    const content = prompt('New content');
    if(content===null) return;
    await api('/blogs/'+idx, {method:'PUT', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title,content})});
    loadPosts();
  }
}

document.getElementById('addForm').addEventListener('submit', addPost);
document.getElementById('postsList').addEventListener('click', onListClick);
window.addEventListener('load', loadPosts);
