<%@ page contentType="text/html; charset=UTF-8" language="java" %>
<%@ taglib prefix="s" uri="/struts-tags" %>
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Not found — Strutted™</title><link rel="stylesheet" href="${pageContext.request.contextPath}/assets/style.css"></head><body>
<header class="site-header"><a class="brand" href="/">Strutted<span>™</span></a><nav><a href="/">Home</a><a href="/how">How it works</a><a href="/about">About us</a></nav></header>
<main class="narrow"><section class="upload-card"><h1>We could not find that image.</h1><s:if test="hasActionErrors()"><div class="alert error"><s:actionerror/></div></s:if><a class="primary-link" href="/">Return to Strutted</a></section></main>
<footer>© 2024 Strutted™ · Image hosting made simple</footer></body></html>
