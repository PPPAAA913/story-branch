// Only the isolated review launch loads this script. Login still uses the normal API.
document.querySelector('.eyebrow').textContent = 'LOCAL DEMO · SYE 6602';
document.querySelector('h1').textContent = '本地演示 / Local demo';
document.querySelector('main > p').textContent = '已填入演示账号，点击登录即可查看六阶段样例。';
document.getElementById('username').value = 'reviewer';
const demoPassword = document.currentScript.dataset.demo;
document.getElementById('password').value = demoPassword;
document.getElementById('login-help').textContent =
  'Sign in to open The Signature. Admin: reviewer · Member: writer · Demo password: ' + demoPassword;
