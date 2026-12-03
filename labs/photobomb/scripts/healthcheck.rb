require 'net/http'
require 'uri'
require 'socket'

root = Net::HTTP.get_response(URI('http://127.0.0.1/'))
raise 'root page failed' unless root.code == '200' && root.body.include?('Photobomb')
raise 'unsupported order tracking is still a clickable link' if root.body.include?('href="#"')
raise 'disabled order tracking label missing' unless root.body.include?('<span class="disabled-nav"')
%w[/catalog /gallery /help].each do |path|
  page = Net::HTTP.get_response(URI('http://127.0.0.1' + path))
  raise "page failed: #{path}" unless page.code == '200'
  raise "dead hash link on #{path}" if page.body.include?('href="#"')
  raise "disabled order tracking label missing on #{path}" unless page.body.include?('<span class="disabled-nav"')
end
printer = Net::HTTP::Get.new(URI('http://127.0.0.1/printer'))
printer.basic_auth('pH0t0', 'b0Mb!')
response = Net::HTTP.start('127.0.0.1', 80) { |http| http.request(printer) }
raise 'printer auth failed' unless response.code == '200' && response.body.include?('Select an image')
raise 'dead hash link on printer page' if response.body.include?('href="#"')
raise 'disabled order tracking label missing on printer page' unless response.body.include?('<span class="disabled-nav"')
# Original application offers twelve images; verify the non-vulnerability gallery
# instead of checking only the attacker-preferred sample photo.
raise 'incomplete photo gallery' unless response.body.scan(/name="photo"/).length == 12
photo = Net::HTTP.get_response(URI('http://127.0.0.1/ui_images/andrea-de-santis-uCFuP0Gc_MM-unsplash.jpg'))
raise 'photo preview missing' unless photo.code == '200' && photo.body.b.start_with?([0xFF, 0xD8].pack("C*"))

# Normal business features must not be placeholder-only routes.
catalog = Net::HTTP.get_response(URI('http://127.0.0.1/catalog'))
raise 'catalog missing' unless catalog.code == '200' && catalog.body.include?('Instant price estimate')
gallery = Net::HTTP.get_response(URI('http://127.0.0.1/gallery'))
raise 'gallery missing' unless gallery.code == '200' && gallery.body.scan(/class="photo-card"/).length == 12
help = Net::HTTP.get_response(URI('http://127.0.0.1/help'))
raise 'printing help missing' unless help.code == '200' && help.body.include?('How do I prepare a print?')
estimate_request = Net::HTTP::Post.new(URI('http://127.0.0.1/estimate'))
estimate_request.set_form_data('dimensions' => '300x200', 'filetype' => 'jpg', 'quantity' => '2')
estimate = Net::HTTP.start('127.0.0.1', 80) { |http| http.request(estimate_request) }
raise 'estimate calculator failed' unless estimate.code == '200' && estimate.body.dup.force_encoding('UTF-8').include?('£10.00')
bad_request = Net::HTTP::Post.new(URI('http://127.0.0.1/estimate'))
bad_request.set_form_data('dimensions' => '300x200', 'filetype' => 'bad', 'quantity' => '2')
bad_estimate = Net::HTTP.start('127.0.0.1', 80) { |http| http.request(bad_request) }
raise 'estimate input validation failed' unless bad_estimate.code == '422'
raise 'unsupported link must be inert' unless root.body.include?('<span class="disabled-nav" aria-disabled="true"')

socket = TCPSocket.new('127.0.0.1', 22)
banner = socket.gets.to_s
socket.close
raise 'SSH is not ready' unless banner.start_with?('SSH-2.0-')
