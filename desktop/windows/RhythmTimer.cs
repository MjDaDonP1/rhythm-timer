/* Rhythm Timer - Hülle für Windows: zeigt assets/index.html mit dem WebView2, das Windows schon mitbringt.
 * Copyright (C) 2026 Marvin Jaenich (ColdFro Games) · SPDX-License-Identifier: GPL-3.0-or-later
 * Gebaut wird mit build.ps1. Bewusst nur C# 5, damit der Compiler reicht, der in jedem Windows steckt. */
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

[assembly: AssemblyTitle("Rhythm Timer")]
[assembly: AssemblyDescription("Produktivitäts-Timer mit Aufwärmspielen")]
[assembly: AssemblyProduct("Rhythm Timer")]
[assembly: AssemblyCompany("ColdFro Games")]
[assembly: AssemblyCopyright("© 2026 Marvin Jaenich (ColdFro Games), GPL-3.0-or-later")]
[assembly: System.Runtime.Versioning.TargetFramework(".NETFramework,Version=v4.6.2")]

static class Program
{
    [STAThread]
    static void Main()
    {
        // Die beiden WebView2-Bibliotheken stecken in der EXE, so bleibt es eine einzige Datei
        AppDomain.CurrentDomain.AssemblyResolve += (s, e) =>
        {
            byte[] dll = Read(new AssemblyName(e.Name).Name + ".dll");
            return dll == null ? null : Assembly.Load(dll);
        };
        bool first;
        using (new Mutex(true, @"Local\online.coldfrogames.rhythmtimer", out first))
        {
            if (first) Run(); else ShowRunning();
        }
    }

    // Eigene Methode: Sie wird erst übersetzt, wenn die Bibliotheken oben gefunden werden können
    [MethodImpl(MethodImplOptions.NoInlining)]
    static void Run()
    {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        try
        {
            Directory.CreateDirectory(Window.Data);
            string loader = Path.Combine(Window.Data, "WebView2Loader.dll");
            byte[] dll = Read("WebView2Loader.dll");
            if (!File.Exists(loader) || !File.ReadAllBytes(loader).SequenceEqual(dll)) File.WriteAllBytes(loader, dll);
            CoreWebView2Environment.SetLoaderDllFolderPath(Window.Data);
            CoreWebView2Environment.GetAvailableBrowserVersionString();
        }
        catch (WebView2RuntimeNotFoundException)
        {
            if (MessageBox.Show("Rhythm Timer braucht „Microsoft Edge WebView2“. In Windows 11 ist es enthalten, auf diesem PC fehlt es.\n\n" +
                "Jetzt die kostenlose Download-Seite von Microsoft öffnen? Danach Rhythm Timer neu starten.",
                "Rhythm Timer", MessageBoxButtons.YesNo, MessageBoxIcon.Information) == DialogResult.Yes)
                Process.Start("https://developer.microsoft.com/microsoft-edge/webview2/#download");
            return;
        }
        catch (Exception e) { Window.Fail(e); return; }
        Application.Run(new Window());
    }

    public static byte[] Read(string name)
    {
        using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream(name))
        {
            if (s == null) return null;
            var m = new MemoryStream();
            s.CopyTo(m);
            return m.ToArray();
        }
    }

    // Zweiter Start: das laufende Fenster nach vorn holen
    static void ShowRunning()
    {
        IntPtr w = FindWindow(null, Window.Caption);
        if (w == IntPtr.Zero) return;
        if (IsIconic(w)) ShowWindow(w, 9);
        SetForegroundWindow(w);
    }

    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern IntPtr FindWindow(string cls, string title);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr w);
    [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr w, int cmd);
    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr w);
}

class Window : Form
{
    public const string Caption = "Rhythm Timer";
    const string Host = "https://rhythm-timer.invalid/";            // gibt es im Internet nie, alles kommt aus der EXE
    static readonly Regex Allowed = new Regex(@"^(https://(coldfrogames\.online|www\.gnu\.org)/|mailto:hello@coldfrogames\.online$)");
    public static readonly string Data = Path.Combine(Environment.GetEnvironmentVariable("LOCALAPPDATA") ??
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "ColdFro Games", "Rhythm Timer");

    // Gleiche Namen wie in der Android-App: So erscheint auch hier der Beenden-Knopf.
    // wakeLock geht über Windows, damit PC und Bildschirm nur während einer Sitzung wach bleiben.
    const string Bridge = @"(function () {
        var post = function (m) { window.chrome.webview.postMessage(m); };
        window.Android = { exitApp: function () { post('exit'); }, licenses: function () { post('licenses'); } };
        Object.defineProperty(navigator, 'wakeLock', { value: { request: function () {
            post('awake');
            return Promise.resolve({ release: function () { post('sleep'); return Promise.resolve(); } });
        } } });
    })();";

    readonly WebView2 view = new WebView2 { Dock = DockStyle.Fill, DefaultBackgroundColor = Color.FromArgb(0x0d, 0x2e, 0x0d) };

    public Window()
    {
        Text = Caption;
        BackColor = view.DefaultBackgroundColor;
        Icon = new Icon(new MemoryStream(Program.Read("icon.ico")));
        AutoScaleMode = AutoScaleMode.None;
        float dpi;
        using (Graphics g = CreateGraphics()) dpi = g.DpiX / 96f;
        Rectangle area = Screen.FromPoint(Cursor.Position).WorkingArea;
        MinimumSize = new Size(Math.Min((int)(360 * dpi), area.Width), Math.Min((int)(600 * dpi), area.Height));
        Size = new Size(Math.Min((int)(460 * dpi), area.Width), Math.Min((int)(820 * dpi), area.Height));
        StartPosition = FormStartPosition.Manual;
        Location = new Point(area.X + (area.Width - Width) / 2, area.Y + (area.Height - Height) / 2);
        Controls.Add(view);
        Load += async (s, e) => { try { await Start(); } catch (Exception x) { Fail(x); Close(); } };
        FormClosed += (s, e) => KeepAwake(false);
    }

    async System.Threading.Tasks.Task Start()
    {
        // Ohne Drosselung kommt das Signal auch pünktlich, wenn das Fenster verdeckt oder minimiert ist.
        // Ohne Namensauflösung lädt die Seite nie etwas aus dem Internet, auch nicht beim Zeigen auf einen Link.
        // Nur die Diagnosedaten, die Microsoft für WebView2 vorschreibt, lassen sich hier nicht abschalten.
        var options = new CoreWebView2EnvironmentOptions("--disable-background-timer-throttling --disable-renderer-backgrounding " +
            "--disable-backgrounding-occluded-windows --disable-background-networking --disable-component-update " +
            "--host-resolver-rules=\"MAP * ~NOTFOUND\"") { IsCustomCrashReportingEnabled = true };   // Absturzberichte bleiben auf dem PC
        var env = await CoreWebView2Environment.CreateAsync(null, Path.Combine(Data, "WebView2"), options);
        await view.EnsureCoreWebView2Async(env);
        CoreWebView2 core = view.CoreWebView2;
        CoreWebView2Settings set = core.Settings;
        set.AreBrowserAcceleratorKeysEnabled = set.AreDefaultContextMenusEnabled = set.AreDevToolsEnabled = false;
        set.IsStatusBarEnabled = set.IsZoomControlEnabled = set.IsReputationCheckingRequired = false;
        set.IsGeneralAutofillEnabled = set.IsPasswordAutosaveEnabled = false;

        core.AddWebResourceRequestedFilter("*", CoreWebView2WebResourceContext.All);
        core.WebResourceRequested += (s, e) => e.Response = Answer(env, e.Request.Uri);
        core.NavigationStarting += (s, e) => e.Cancel = !e.Uri.StartsWith(Host);
        core.PermissionRequested += (s, e) => e.State = CoreWebView2PermissionState.Deny;
        core.NewWindowRequested += (s, e) => { e.Handled = true; if (Allowed.IsMatch(e.Uri)) Open(e.Uri); };
        core.WebMessageReceived += (s, e) => Message(e.TryGetWebMessageAsString());
        core.ProcessFailed += (s, e) => { if (e.ProcessFailedKind == CoreWebView2ProcessFailedKind.RenderProcessExited) core.Reload(); };
        await core.AddScriptToExecuteOnDocumentCreatedAsync(Bridge);
        core.Navigate(Host + "index.html");
        view.Focus();
    }

    // Alles kommt aus der EXE. Fremde Adressen bekommen nie eine Antwort aus dem Internet.
    static CoreWebView2WebResourceResponse Answer(CoreWebView2Environment env, string uri)
    {
        byte[] file = uri.StartsWith(Host) ? Program.Read("web/" + uri.Substring(Host.Length)) : null;
        if (file == null) return env.CreateWebResourceResponse(null, 404, "Not Found", "");
        string type = uri.EndsWith(".html") ? "text/html; charset=utf-8" : uri.EndsWith(".png") ? "image/png" : "application/manifest+json";
        return env.CreateWebResourceResponse(new MemoryStream(file), 200, "OK", "Content-Type: " + type + "\r\n" +
            "Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data:; manifest-src 'self'");
    }

    void Message(string what)
    {
        if (what == "exit") Close();
        else if (what == "awake" || what == "sleep") KeepAwake(what == "awake");
        else if (what == "licenses")
        {
            string file = Path.Combine(Data, "Lizenz WebView2.txt");
            File.WriteAllBytes(file, Program.Read("LICENSE.WebView2.txt"));
            Open(file);
        }
    }

    static void Open(string target)
    {
        try { Process.Start(target); } catch (Exception) { /* kein Browser oder Mailprogramm eingerichtet */ }
    }

    public static void Fail(Exception e)
    {
        MessageBox.Show("Rhythm Timer konnte nicht starten.\n\n" + e.Message, Caption, MessageBoxButtons.OK, MessageBoxIcon.Error);
    }

    // Auf einen Bildschirm mit anderer Skalierung gezogen: Windows nennt die passende Größe
    protected override void WndProc(ref Message m)
    {
        if (m.Msg == 0x02E0)
        {
            var r = (Rect)Marshal.PtrToStructure(m.LParam, typeof(Rect));
            SetBounds(r.Left, r.Top, r.Right - r.Left, r.Bottom - r.Top);
        }
        base.WndProc(ref m);
    }

    struct Rect { public int Left, Top, Right, Bottom; }

    static void KeepAwake(bool on) { SetThreadExecutionState(on ? 0x80000003u : 0x80000000u); }
    [DllImport("kernel32.dll")] static extern uint SetThreadExecutionState(uint flags);
}
