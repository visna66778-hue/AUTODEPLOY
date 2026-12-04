const api = async path => {
  const response = await fetch(`/api${path}`);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  return data;
};

async function refresh() {
  const status = document.querySelector('#status');
  const checked = new Date().toLocaleTimeString('ru-RU');
  try {
    const [health, info] = await Promise.all([api('/'), api('/info')]);
    document.querySelector('#app').textContent = info.app;
    document.querySelector('#framework').textContent = info.framework;
    document.querySelector('#python').textContent = info.python;
    status.classList.toggle('online', health.status === 'ok');
    status.querySelector('span').textContent = health.status === 'ok' ? 'Backend работает' : 'Нет ответа';
  } catch {
    status.classList.remove('online');
    status.querySelector('span').textContent = 'Backend недоступен';
    document.querySelector('#app').textContent = 'Нет соединения';
  }
  document.querySelector('#checked').textContent = checked;
}

document.querySelectorAll('form[data-operation]').forEach(form => {
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const out = form.querySelector('output');
    const button = form.querySelector('button');
    const { a, b } = form.elements;
    if (!a.value || !b.value) {
      out.textContent = 'Укажите оба числа';
      out.className = 'result error';
      return;
    }
    if (form.dataset.operation === 'divide' && Number(b.value) === 0) {
      out.textContent = 'На ноль делить нельзя';
      out.className = 'result error';
      return;
    }
    out.textContent = 'Запрос…';
    out.className = 'result';
    button.disabled = true;
    try {
      const data = await api(`/${form.dataset.operation}/${encodeURIComponent(a.value)}/${encodeURIComponent(b.value)}`);
      const value = data.sum ?? data.result;
      out.textContent = '';
      const label = document.createTextNode('Результат: ');
      const strong = document.createElement('strong');
      strong.textContent = value;
      out.append(label, strong);
    } catch (error) {
      out.textContent = error.message;
      out.className = 'result error';
    } finally {
      button.disabled = false;
    }
  });
});

document.querySelector('#ping').addEventListener('click', async () => {
  const out = document.querySelector('#pingResult');
  out.textContent = 'Запрос…';
  try {
    const data = await api('/');
    out.textContent = `${data.message} · ${data.status}`;
    out.className = 'result';
  } catch (error) {
    out.textContent = error.message;
    out.className = 'result error';
  }
});

refresh();
setInterval(refresh, 15000);
