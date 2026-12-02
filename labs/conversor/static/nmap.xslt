<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" indent="yes"/>
  <xsl:template match="/">
    <html><head><title>Nmap Scan Results</title></head>
    <body><h1>Nmap Scan Report</h1>
      <xsl:for-each select="nmaprun/host">
        <h2><xsl:value-of select="address[@addrtype='ipv4']/@addr"/></h2>
        <table border="1"><tr><th>Port</th><th>Protocol</th><th>Service</th><th>State</th></tr>
          <xsl:for-each select="ports/port"><tr>
            <td><xsl:value-of select="@portid"/></td>
            <td><xsl:value-of select="@protocol"/></td>
            <td><xsl:value-of select="service/@name"/></td>
            <td><xsl:value-of select="state/@state"/></td>
          </tr></xsl:for-each>
        </table>
      </xsl:for-each>
    </body></html>
  </xsl:template>
</xsl:stylesheet>
