// Corre dentro del Windows escondido, sin ventana. Abre lo que se le pide desde Linux (así una segunda app no le quita las ventanas a la primera)
// y cierra la sesión cuando ya no queda ninguna ventana de Office.
using System; using System.Diagnostics; using System.IO; using System.Linq; using System.Threading;
static class Agente {
  const string PEDIDOS = @"\\host.lan\Data\pedidos", OFFICE = @"C:\Program Files\Microsoft Office\root\Office16\";
  static void Main() {
    bool solo; using (var m = new Mutex(true, "MoonOSOficina", out solo)) { if (!solo) return;
      int yo = Process.GetCurrentProcess().SessionId; DateTime visto = DateTime.Now.AddSeconds(40);
      while (true) {
        try { foreach (var f in Directory.GetFiles(PEDIDOS, "*.txt").OrderBy(x => x)) {
          var l = File.ReadAllLines(f); File.Delete(f); string exe = l[0] == "word" ? "WINWORD.EXE" : l[0] == "excel" ? "EXCEL.EXE" : l[0] == "powerpoint" ? "POWERPNT.EXE" : null;
          if (exe == null) continue;
          Process.Start(new ProcessStartInfo(OFFICE + exe, l.Length > 1 && l[1] != "" ? "\"" + l[1].Replace("\"", "") + "\"" : "") { UseShellExecute = false }); visto = DateTime.Now.AddSeconds(40);
        } } catch (IOException) { } catch (UnauthorizedAccessException) { } catch (System.ComponentModel.Win32Exception) { }
        if (new[] { "WINWORD", "EXCEL", "POWERPNT" }.Any(n => Process.GetProcessesByName(n).Any(p => p.SessionId == yo && p.MainWindowHandle != IntPtr.Zero))) { var t = DateTime.Now.AddSeconds(6); if (t > visto) visto = t; }
        if (DateTime.Now > visto) { Process.Start(new ProcessStartInfo("shutdown.exe", "/l") { UseShellExecute = false, CreateNoWindow = true }); return; }
        Thread.Sleep(300);
      } } } }
