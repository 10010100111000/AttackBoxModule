# Photobomb application reconstructed from public retired-machine evidence.
# The vulnerable route preserves the observed prefix validation + shell command.
require 'sinatra'

set :public_folder, File.expand_path('public', __dir__)
set :bind, '127.0.0.1'
set :port, 4567

get '/' do
  content_type :html
  <<~HTML
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Photobomb</title>
      <link type="text/css" rel="stylesheet" href="/styles.css" media="all" />
      <script src="/photobomb.js"></script>
    </head>
    <body>
      <div id="container">
        <header><h1><a href="/">Photobomb</a></h1></header>
        <nav class="site-nav" aria-label="Site navigation">
  <a href="/">Home</a>
  <a href="/catalog">Products &amp; prices</a>
  <a href="/gallery">Photo gallery</a>
  <a href="/help">Help</a>
  <span class="disabled-nav" aria-disabled="true" title="Order tracking is not available">Order tracking</span>
</nav>
        <article>
          <h2>Welcome to your new Photobomb franchise!</h2>
          <p>You will soon be making an amazing income selling premium photographic gifts.</p>
          <p>This state of-the-art web application is your gateway to this fantastic new life. Your wish is its command.</p>
          <section class="home-grid">
            <div class="feature"><h3>Choose your gift</h3><p>Browse print sizes, formats, and estimated production prices before printing.</p><a href="/catalog">Explore products</a></div>
            <div class="feature"><h3>Pick a photograph</h3><p>Look through the available photo library and preview each image at full resolution.</p><a href="/gallery">Browse photos</a></div>
            <div class="feature"><h3>Prepare your print</h3><p>Use the printer to resize an image for your chosen product. Your welcome pack contains access details.</p><a href="/printer" class="creds">Open printer</a></div>
          </section>
          <p>Not sure how to prepare your images? <a href="/help">Read the printing guide</a>.</p>
          <p>If you have any problems with your printer, please call our Technical Support team on 4 4283 77468377.</p>
        </article>
      </div>
    </body>
    </html>
  HTML
end


# Normal franchise functions: product information, gallery and a working
# quote calculator. These routes never execute user-supplied shell commands.
PRODUCTS = [
  { title: 'Mousemat', dimensions: '3000x2000', price: 19.00, details: 'Full desk-sized print.' },
  { title: 'Mug', dimensions: '1000x1500', price: 12.50, details: 'Portrait wrap for ceramic mugs.' },
  { title: 'Phone cover', dimensions: '600x400', price: 15.00, details: 'Compact photo print for a case.' },
  { title: 'Keyring', dimensions: '300x200', price: 5.00, details: 'Small everyday keepsake.' },
  { title: 'USB stick', dimensions: '150x100', price: 8.00, details: 'Miniature photo panel.' },
  { title: 'Micro SD card', dimensions: '30x20', price: 3.00, details: 'Tiny-label size.' }
].freeze

def site_page(title, body)
  <<~HTML
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>#{title} | Photobomb</title>
      <link rel="stylesheet" href="/styles.css">
    </head>
    <body>
      <div id="container">
        <header><h1><a href="/">Photobomb</a></h1></header>
        <nav class="site-nav" aria-label="Site navigation">
          <a href="/">Home</a><a href="/catalog">Products &amp; prices</a>
          <a href="/gallery">Photo gallery</a><a href="/help">Help</a>
          <span class="disabled-nav" aria-disabled="true" title="Order tracking is not available">Order tracking</span>
        </nav>
        <article><h2>#{title}</h2>#{body}</article>
      </div>
    </body>
    </html>
  HTML
end

get '/catalog' do
  product_cards = PRODUCTS.map do |product|
    <<~HTML
      <div class="feature">
        <h3>#{product[:title]}</h3>
        <p>#{product[:details]}</p>
        <p>Print size: <strong>#{product[:dimensions]}</strong></p>
        <p>From <strong>£#{format('%.2f', product[:price])}</strong> per item</p>
      </div>
    HTML
  end.join

  options = PRODUCTS.map do |product|
    %(<option value="#{product[:dimensions]}">#{product[:title]} — #{product[:dimensions]}</option>)
  end.join
  body = <<~HTML
    <p>Explore the range of photographic gifts and estimate printing costs before visiting the printer.</p>
    <section class="home-grid">#{product_cards}</section>
    <section class="panel">
      <h3>Instant price estimate</h3>
      <form action="/estimate" method="post" class="quote-form">
        <label for="product">Product</label>
        <select id="product" name="dimensions" required>#{options}</select>
        <label for="format">Image format</label>
        <select id="format" name="filetype"><option value="jpg">JPG</option><option value="png">PNG</option></select>
        <label for="quantity">Quantity</label>
        <input id="quantity" type="number" name="quantity" value="1" min="1" max="50" required>
        <button type="submit">Calculate estimate</button>
      </form>
      <p>Prices are for preparing prints; checkout and order tracking are not available on this local franchise portal.</p>
    </section>
    <p>Ready to print? <a href="/printer">Open the printer</a> (welcome pack required).</p>
  HTML
  content_type :html
  site_page('Products & prices', body)
end

post '/estimate' do
  product = PRODUCTS.find { |item| item[:dimensions] == params[:dimensions].to_s }
  filetype = params[:filetype].to_s
  quantity = params[:quantity].to_s
  unless product && %w[jpg png].include?(filetype) && quantity.match?(/\A(?:[1-9]|[1-4][0-9]|50)\z/)
    status 422
    content_type :html
    halt 422, site_page('Invalid estimate', '<p>Choose a listed product, valid image format, and quantity of 1–50.</p><p><a href="/catalog">Return to products</a></p>')
  end
  count = quantity.to_i
  amount = product[:price] * count
  body = <<~HTML
    <section class="panel">
      <h3>Estimate prepared</h3>
      <p>Product: <strong>#{product[:title]}</strong> (#{product[:dimensions]})</p>
      <p>Image format: <strong>#{filetype.upcase}</strong></p>
      <p>Quantity: <strong>#{count}</strong></p>
      <p>Estimated total: <strong>£#{format('%.2f', amount)}</strong></p>
      <p>No order has been placed; this is a print preparation estimate.</p>
      <p><a href="/catalog">Change selections</a> · <a href="/printer">Prepare print</a></p>
    </section>
  HTML
  content_type :html
  site_page('Your estimate', body)
end

get '/gallery' do
  images = Dir.glob('public/ui_images/*.jpg').sort
  cards = images.each_with_index.map do |path, index|
    photo = File.basename(path)
    <<~HTML
      <div class="photo-card">
        <a href="/ui_images/#{photo}"><img src="/ui_images/#{photo}" alt="Gallery photo #{index + 1}" loading="lazy"></a>
        <span>Photo #{index + 1} · <a href="/ui_images/#{photo}">View full image</a></span>
      </div>
    HTML
  end.join
  content_type :html
  site_page('Photo gallery', %(<p>Preview the #{images.length} photographs available for your printed gifts.</p><section class="gallery-grid">#{cards}</section><p><a href="/catalog">Compare print products</a> or <a href="/printer">open the printer</a>.</p>))
end

get '/help' do
  content_type :html
  site_page('Printing help', <<~HTML)
    <section class="panel">
      <h3>How do I prepare a print?</h3>
      <p>Preview photos in the <a href="/gallery">gallery</a> and note the photo number. In the <a href="/printer">printer</a>, hover over a thumbnail to check its number. Select the photo, choose a file format and print size, then download the resized copy. Printer access details are included in the franchise welcome pack.</p>
      <h3>Which file format should I choose?</h3>
      <p>JPG is usually smaller and compatible with most photo printing services. PNG is also available for printers that require it.</p>
      <h3>Can I check a price first?</h3>
      <p>Yes. Choose a product, image format and quantity in <a href="/catalog">Products &amp; prices</a>, then click <strong>Calculate estimate</strong>. This does not place an order.</p>
      <h3>What if a print fails?</h3>
      <p>Try another image size or format. For hardware problems, contact the technical support number from your welcome pack.</p>
    </section>
  HTML
end

get '/printer' do
  images = ''
  checked = ' checked="checked" '
  Dir.glob('public/ui_images/*.jpg').sort.each_with_index do |jpg_filename, index|
    img_src = jpg_filename.sub('public/', '')
    img_name = jpg_filename.sub('public/ui_images/', '')
    photo_label = 'Photo ' + (index + 1).to_s
    images += '<input type="radio" name="photo" value="' + img_name + '" id="' + img_name + '" aria-label="' + photo_label + '"' + checked + '/><label for="' + img_name + '" title="' + photo_label + '" style="background-image: url(' + img_src + ')"></label>'
    checked = ''
  end

  content_type :html
  <<~HTML
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Photobomb</title>
      <link type="text/css" rel="stylesheet" href="/styles.css" media="all" />
    </head>
    <body>
      <div id="container">
        <header><h1><a href="/">Photobomb</a></h1></header>
        <nav class="site-nav" aria-label="Site navigation">
  <a href="/">Home</a>
  <a href="/catalog">Products &amp; prices</a>
  <a href="/gallery">Photo gallery</a>
  <a href="/help">Help</a>
  <span class="disabled-nav" aria-disabled="true" title="Order tracking is not available">Order tracking</span>
</nav>
        <form id="photo-form" action="/printer" method="post">
          <h3>Select an image</h3>
          <fieldset id="image-wrapper">#{images}</fieldset>
          <fieldset id="image-settings">
            <label for="filetype">File type</label>
            <select id="filetype" name="filetype" title="JPGs work on most printers, but some people think PNGs give better quality">
              <option value="jpg">JPG</option>
              <option value="png">PNG</option>
            </select>
            <div class="product-list">
              <input type="radio" name="dimensions" value="3000x2000" id="3000x2000" checked="checked"/><label for="3000x2000">3000x2000 - mousemat</label>
              <input type="radio" name="dimensions" value="1000x1500" id="1000x1500"/><label for="1000x1500">1000x1500 - mug</label>
              <input type="radio" name="dimensions" value="600x400" id="600x400"/><label for="600x400">600x400 - phone cover</label>
              <input type="radio" name="dimensions" value="300x200" id="300x200"/><label for="300x200">300x200 - keyring</label>
              <input type="radio" name="dimensions" value="150x100" id="150x100"/><label for="150x100">150x100 - usb stick</label>
              <input type="radio" name="dimensions" value="30x20" id="30x20"/><label for="30x20">30x20 - micro SD card</label>
            </div>
          </fieldset>
          <div class="controls"><button type="submit">download photo to print</button></div>
        </form>
      </div>
    </body>
    </html>
  HTML
end

post '/printer' do
  photo = params[:photo].to_s
  filetype = params[:filetype].to_s
  dimensions = params[:dimensions].to_s

  if photo.include?('..') || photo.include?('/')
    halt 500, 'Invalid photo.'
  end
  if !FileTest.exist?("source_images/" + photo)
    halt 500, 'Source photo does not exist.'
  end
  if !filetype.match(/^(png|jpg)/)
    halt 500, 'Invalid filetype.'
  end
  if !dimensions.match(/^[0-9]+x[0-9]+$/)
    halt 500, 'Invalid dimensions.'
  end

  case filetype
  when 'png'
    content_type 'image/png'
  when 'jpg'
    content_type 'image/jpeg'
  end

  filename = photo.sub('.jpg', '') + '_' + dimensions + '.' + filetype
  response['Content-Disposition'] = "attachment; filename=#{filename}"

  unless File.exists?('resized_images/' + filename)
    command = 'convert source_images/' + photo + ' -resize ' + dimensions + ' resized_images/' + filename
    puts "Executing: #{command}"
    system(command)
  else
    puts 'File already exists.'
  end

  if File.exists?('resized_images/' + filename)
    halt 200, {}, IO.read('resized_images/' + filename)
  end
  halt 500, 'Failed to generate a copy of ' + photo
end
