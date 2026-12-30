#import <WebKit/WebKit.h>

// 仅测试构建启用，在窗口内完成操作再读取页面结果。
void capture(void *ptr) {
    WKWebView *web = (__bridge WKWebView *)ptr;
    NSString *path = NSProcessInfo.processInfo.environment[@"SNAPSHOT"];
    if (!path.length) exit(2);
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 2*NSEC_PER_SEC),dispatch_get_main_queue(), ^{
        [web evaluateJavaScript:@"document.querySelector('[data-run]').click()" completionHandler:^(id __unused result,NSError *err){
            if (err) { NSLog(@"%@",err); exit(3); }
            [web evaluateJavaScript:@"document.querySelector('#feedback').textContent" completionHandler:^(id text,NSError *error){
                if (error || ![text isEqual:@"清单已生成 · 2 份"]) { NSLog(@"%@",text); exit(4); }
                [web takeSnapshotWithConfiguration:nil completionHandler:^(NSImage *im,NSError *failure){
                    if (failure) exit(5);
                    NSBitmapImageRep *rep=[NSBitmapImageRep imageRepWithData:im.TIFFRepresentation];
                    NSData *bytes=[rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
                    exit(bytes.length && [bytes writeToFile:path atomically:YES] ? 0 : 6);
                }];
            }];
        }];
    });
}
