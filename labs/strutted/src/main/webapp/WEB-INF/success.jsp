<%@ page contentType="text/html; charset=UTF-8" language="java" %>
<%@ taglib prefix="s" uri="/struts-tags" %>
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Upload complete — Strutted™</title><link rel="stylesheet" href="${pageContext.request.contextPath}/assets/style.css"></head><body>
<header class="site-header"><a class="brand" href="/">Strutted<span>™</span></a><nav><a href="/">Home</a><a href="/how">How it works</a><a href="/about">About us</a><a href="/download.action">Download</a></nav></header>
<main class="narrow"><section class="upload-card"><div class="success-mark">✓</div><h1>Your image is ready.</h1><p class="muted">The upload has been stored and a share link has been created.</p>
<div class="share-box"><label for="share-link">Shareable link</label><div class="share-controls"><input id="share-link" type="text" readonly value="<s:property value='shortenedUrl'/>"><button class="secondary-button" id="copy-link" type="button">Copy link</button></div></div>
<div class="preview"><img src="<s:property value='imagePath'/>" alt="Uploaded image preview"></div><a class="text-link" href="/">Upload another image</a></section></main>
<footer>© 2024 Strutted™ · Image hosting made simple</footer>
<script>(function(){const b=document.getElementById('copy-link'),f=document.getElementById('share-link');b.addEventListener('click',async function(){f.select();f.setSelectionRange(0,f.value.length);try{if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(f.value);}else if(!document.execCommand('copy')){throw new Error('copy unavailable');}b.textContent='Copied';}catch(e){b.textContent='Select link to copy';}});})();</script>
</body></html>
