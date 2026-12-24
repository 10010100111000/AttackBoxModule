local parser = require "resty.multipart.parser"
local allowed = { jpg = true, jpeg = true, png = true }
ngx.req.read_body()
local body = ngx.req.get_body_data()
if not body then
 local body_file = ngx.req.get_body_file()
 if body_file then local f=io.open(body_file,"rb"); if f then body=f:read("*a");f:close() end end
end
if not body then return ngx.exit(ngx.HTTP_BAD_REQUEST) end
local multipart = parser.new(body,ngx.var.http_content_type)
if not multipart then return ngx.exit(ngx.HTTP_BAD_REQUEST) end
local found=false
while true do
 local part,name,_mime,filename=multipart:parse_part()
 if part==nil then break end
 if name=="file" then
  found=true
  local ext=filename and filename:match("%.([%w]+)$")
  if not ext or not allowed[string.lower(ext)] then
   ngx.status=ngx.HTTP_UNSUPPORTED_MEDIA_TYPE
   ngx.say("evidence must be a JPG, JPEG or PNG image")
   return ngx.exit(ngx.HTTP_UNSUPPORTED_MEDIA_TYPE)
  end
 end
end
if not found then return ngx.exit(ngx.HTTP_BAD_REQUEST) end
