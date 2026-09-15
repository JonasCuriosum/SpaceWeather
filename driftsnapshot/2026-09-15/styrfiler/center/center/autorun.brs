Sub Main()
  screen = CreateObject("roRectangle", 0, 0, 1920, 1080)
  inspector = { port: 3000 }
  config = {
    nodejs_enabled: true,
    brightsign_js_objects_enabled: true,
    inspector_server: inspector,
    url: "file:///storage/sd/index.html?role=center&centerUrl=http://130.239.68.175:8080",
    storage_path: "storage/sd",
    storage_quota: 1073741824
  }

  html = CreateObject("roHtmlWidget", screen, config)
  html.Show()

  while true
    msg = Wait(0, html.GetMessagePort())
  end while
End Sub
