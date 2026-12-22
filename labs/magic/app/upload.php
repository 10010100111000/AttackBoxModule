<?php
session_start();
if(empty($_SESSION['logged_in'])){header('Location: login.php');exit;}
$message='';$kind='';
if($_SERVER['REQUEST_METHOD']==='POST' && isset($_FILES['image'])){
 $allowed=['2','3'];$ok=1;$dir=__DIR__.'/images/uploads/';$filename=basename($_FILES['image']['name']);$target=$dir.$filename;$ext=strtolower(pathinfo($target,PATHINFO_EXTENSION));
 if($_FILES['image']['error']!==UPLOAD_ERR_OK){$message='The upload could not be completed.';$ok=0;}
 if($ext!='jpg' && $ext!='png' && $ext!='jpeg'){$message='Sorry, only JPG, JPEG & PNG files are allowed.';$ok=0;}
 if($ok===1){$check=exif_imagetype($_FILES['image']['tmp_name']);if(!in_array((string)$check,$allowed,true)){$message='What are you trying to do there?';$ok=0;}}
 if($ok===1){if(file_exists($target)){$message='A file with that name is already in the archive.';$ok=0;}elseif(move_uploaded_file($_FILES['image']['tmp_name'],$target)){$message='Upload complete. Your photograph has been added to the archive.';$kind='success';}else{$message='The photograph could not be saved.';$ok=0;}}
 if($ok===0)$kind='error';
}
?><!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Magic — Add a photograph</title><link rel="stylesheet" href="assets/css/main.css"><link rel="stylesheet" href="assets/css/magic.css"></head><body><div id="wrapper"><header id="header"><div class="inner"><a class="logo" href="index.php">MAGIC</a><nav><ul><li><a href="index.php">Gallery</a></li><li><a href="logout.php">Sign out</a></li></ul></nav></div></header><main id="main"><div class="inner"><header class="major"><p class="eyebrow">MEMBERS AREA</p><h1>Add a photograph</h1><p>Choose an image to add it to the public collection.</p></header><section class="form-panel"><?php if($message!==''): ?><p class="notice <?=htmlspecialchars($kind,ENT_QUOTES,'UTF-8')?>"><?=htmlspecialchars($message,ENT_QUOTES,'UTF-8')?></p><?php endif; ?><form method="post" enctype="multipart/form-data"><div class="fields"><div class="field"><label for="image">Photograph</label><input type="file" id="image" name="image" accept=".jpg,.jpeg,.png" required></div></div><ul class="actions"><li><button class="primary" type="submit">Upload image</button></li><li><a class="button" href="index.php">View gallery</a></li></ul></form></section></div></main></div></body></html>