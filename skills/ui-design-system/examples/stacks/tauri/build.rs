fn main() {
    #[cfg(all(target_os = "macos", feature = "verify"))]
    cc::Build::new()
        .file("verify.m")
        .flag("-fobjc-arc")
        .flag("-fblocks")
        .compile("verify");
    tauri_build::build()
}
