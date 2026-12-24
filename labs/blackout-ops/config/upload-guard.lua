local parser = require "resty.multipart.parser"

local allowed_extensions = { "jpg", "png", "gif" }

ngx.req.read_body()
local body = ngx.req.get_body_data()

if not body then
    local body_file = ngx.req.get_body_file()
    if body_file then
        local file, err = io.open(body_file, "rb")
        if file then
            body = file:read("*all")
            file:close()
        else
            ngx.log(ngx.ERR, "failed to open body file: " .. (err or "unknown error"))
        end
    end
end

if not body then
    ngx.log(ngx.ERR, "Request body is empty")
    return ngx.exit(ngx.HTTP_BAD_REQUEST)
end

local multipart, err = parser.new(body, ngx.var.http_content_type)
if not multipart then
    ngx.log(ngx.ERR, "failed to create multipart parser: " .. (err or "unknown error"))
    return ngx.exit(ngx.HTTP_BAD_REQUEST)
end

while true do
    local part_body, name, mime, filename = multipart:parse_part()
    if not part_body then
        break
    end

    if filename then
        local extension = string.match(filename, "%.([^.]+)$")
        if extension then
            extension = extension:lower()
            local allowed = false
            for _, ext in ipairs(allowed_extensions) do
                if ext == extension then
                    allowed = true
                    break
                end
            end
            if not allowed then
                ngx.log(ngx.ERR, "File extension not allowed: " .. extension)
                return ngx.exit(ngx.HTTP_BAD_REQUEST)
            end
        end
    end
end

ngx.req.set_body_data(body)
