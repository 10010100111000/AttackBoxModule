#!/usr/bin/env ruby
# Remove JSONC comments from legacy Camaleon plugin manifests before the
# pinned Camaleon 2.9.0 loader calls strict JSON.parse.
require "json"

def strip_json_comments(source)
  output = +""
  index = 0
  in_string = false
  escaped = false

  while index < source.length
    char = source[index]
    following = source[index + 1]

    if in_string
      output << char
      if escaped
        escaped = false
      elsif char == "\\"
        escaped = true
      elsif char == '"'
        in_string = false
      end
      index += 1
      next
    end

    if char == '"'
      in_string = true
      output << char
      index += 1
    elsif char == "/" && following == "/"
      index += 2
      index += 1 while index < source.length && source[index] != "\n"
    elsif char == "/" && following == "*"
      index += 2
      closing = source.index("*/", index)
      raise "Unterminated JSON block comment" unless closing
      index = closing + 2
    else
      output << char
      index += 1
    end
  end

  output
end

ARGV.each do |path|
  original = File.read(path)
  cleaned = strip_json_comments(original)
  JSON.parse(cleaned)
  File.write(path, cleaned) unless cleaned == original
  puts "Validated #{path}"
end
