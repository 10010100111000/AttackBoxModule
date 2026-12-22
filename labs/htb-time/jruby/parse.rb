require 'java'

Dir["/opt/json_project/classpath/*.jar"].each do |jar|
  require jar
end

java_import 'com.fasterxml.jackson.databind.ObjectMapper'
java_import 'com.fasterxml.jackson.databind.SerializationFeature'

unless ARGV.length == 1
  STDERR.puts 'Usage: parse.rb <json-file>'
  exit 64
end

content = File.read(ARGV[0])
puts content

mapper = ObjectMapper.new
mapper.enableDefaultTyping
mapper.configure(SerializationFeature::FAIL_ON_EMPTY_BEANS, false)

obj = mapper.readValue(content, java.lang.Object.java_class)
puts "stringified: " + mapper.writeValueAsString(obj)
