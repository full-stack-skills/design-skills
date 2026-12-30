#[cfg(all(target_os = "macos", feature = "verify"))]
extern "C" {
    fn capture(window: *mut std::ffi::c_void);
}

fn main() {
    let builder = tauri::Builder::default();
    #[cfg(all(target_os = "macos", feature = "verify"))]
    let builder = builder.setup(|app| {
        use tauri::Manager;
        let window = app.get_webview_window("main").ok_or("缺少主窗口")?;
        window.with_webview(|view| {
            // 仅在验收构建中，主线程将当前 WKWebView 传给持有强引用的快照回调。
            unsafe { capture(view.inner().cast()) };
        })?;
        Ok(())
    });
    builder
        .run(tauri::generate_context!())
        .expect("桌面工作台启动失败");
}
