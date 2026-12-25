(() => {
 const modal=document.getElementById('resetModal'), openButton=document.getElementById('forgotPasswordLink'), closeButton=document.getElementById('closeResetModal'), form=document.getElementById('resetPasswordForm'), message=document.getElementById('resetMessage');
 if(!modal||!openButton||!closeButton||!form||!message)return;
 openButton.addEventListener('click',()=>{modal.hidden=false;message.textContent='';document.getElementById('resetUsername').focus();});
 closeButton.addEventListener('click',()=>{modal.hidden=true;});
 modal.addEventListener('click',e=>{if(e.target===modal)modal.hidden=true;});
 form.addEventListener('submit',async e=>{
  e.preventDefault();message.textContent='Sending reset request...';
  try{
   const response=await fetch('reset_password.php',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(new FormData(form)).toString()});
   const data=await response.json();
   if(data.error){message.textContent=data.error;return;}
   message.textContent='Password reset successful! Timestamp: '+String(data.timestamp||'');
  }catch(error){message.textContent='An error occurred while resetting the password.';}
 });
})();
