<%@ page contentType="text/html; charset=UTF-8" language="java" %>
<%@ taglib prefix="s" uri="/struts-tags" %>
<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Strutted™ — Instant Image Hosting</title><link rel="stylesheet" href="${pageContext.request.contextPath}/assets/style.css">
</head><body>
<header class="site-header"><a class="brand" href="/">Strutted<span>™</span></a><nav><a class="active" href="/">Home</a><a href="/how">How it works</a><a href="/about">About us</a><a href="/download.action">Download</a></nav></header>
<main><section class="hero"><p class="eyebrow">Simple image sharing</p><h1>Your images, ready to share.</h1><p>Upload an image and receive a unique link you can send to anyone.</p></section>
<section class="upload-card"><div class="card-icon">↥</div><h2>Upload an image</h2><p class="muted">JPEG, PNG and GIF files up to 2 MB.</p>
<s:if test="hasActionErrors()"><div class="alert error"><s:actionerror/></div></s:if><s:if test="hasFieldErrors()"><div class="alert error"><s:fielderror/></div></s:if>
<form action="${pageContext.request.contextPath}/upload.action" method="post" enctype="multipart/form-data">
<label class="file-label" for="upload">Choose an image</label><input id="upload" name="upload" type="file" accept="image/jpeg,image/png,image/gif" required>
<button class="primary-button" type="submit">Upload image</button></form>
<p class="small muted">By uploading, you confirm that you have permission to share this image.</p></section>
<section class="feature-row"><article><strong>Fast</strong><span>Share a link in seconds.</span></article><article><strong>Simple</strong><span>No account required.</span></article><article><strong>Accessible</strong><span>Open your images from any browser.</span></article></section></main>
<footer>© 2024 Strutted™ · Image hosting made simple</footer></body></html>
