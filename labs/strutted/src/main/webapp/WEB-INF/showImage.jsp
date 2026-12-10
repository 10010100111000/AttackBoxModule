<%@ page contentType="text/html; charset=UTF-8" language="java" %>
<%@ taglib prefix="s" uri="/struts-tags" %>
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Shared image — Strutted™</title><link rel="stylesheet" href="${pageContext.request.contextPath}/assets/style.css"></head><body>
<header class="site-header"><a class="brand" href="/">Strutted<span>™</span></a><nav><a href="/">Home</a><a href="/how">How it works</a><a href="/about">About us</a><a href="/download.action">Download</a></nav></header>
<main class="narrow"><section class="upload-card"><p class="eyebrow">Shared image</p><h1>Someone shared an image with you.</h1><div class="preview"><img src="${pageContext.request.contextPath}/<s:property value='imagePath'/>" alt="Shared image"></div><a class="primary-link" href="${pageContext.request.contextPath}/<s:property value='imagePath'/>" download>Download image</a><p><a class="text-link" href="/">Share an image of your own</a></p></section></main>
<footer>© 2024 Strutted™ · Image hosting made simple</footer></body></html>
