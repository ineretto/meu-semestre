// Lista as propriedades (filtráveis/ordenáveis) que o app Atalhos conhece para fotos/imagens/arquivos.
#import <Foundation/Foundation.h>
#import <dlfcn.h>
#import <objc/message.h>
#import <objc/runtime.h>

static id get(id o, NSString *k) { @try { return [o valueForKey:k]; } @catch (NSException *e) { return nil; } }

int main(int argc, char **argv) { @autoreleasepool {
  for (NSString *f in @[@"ContentKit", @"WorkflowKit", @"ActionKit", @"ActionKitUI", @"ContentKitUI"]) {
    NSString *p = [NSString stringWithFormat:@"/System/Library/PrivateFrameworks/%@.framework/%@", f, f];
    void *h = dlopen(p.UTF8String, RTLD_NOW);
    printf("dlopen %s -> %s\n", f.UTF8String, h ? "ok" : dlerror());
  }
  BOOL dumped = NO;
  for (NSString *cn in @[@"WFPhotoMediaContentItem", @"WFImageContentItem", @"WFGenericFileContentItem"]) {
    Class c = NSClassFromString(cn);
    printf("\n=== %s %s (super %s)\n", cn.UTF8String, c ? "found" : "MISSING", c ? class_getName(class_getSuperclass(c)) : "-");
    if (!c) continue;
    NSArray *props = nil;
    for (NSString *sn in @[@"allProperties", @"properties"]) {
      SEL s = NSSelectorFromString(sn);
      if ([c respondsToSelector:s]) { props = ((id(*)(id,SEL))objc_msgSend)(c, s); printf("via +%s: %lu\n", sn.UTF8String, (unsigned long)props.count); break; }
    }
    for (id p in props) {
      if (!dumped) {
        dumped = YES;
        unsigned n = 0; Method *m = class_copyMethodList([p class], &n);
        printf("[methods of %s]", class_getName([p class]));
        for (unsigned i = 0; i < n; i++) printf(" %s", sel_getName(method_getName(m[i])));
        printf("\n"); free(m);
      }
      printf("  %-28s class=%-22s filterable=%s sortable=%s irrational=%s\n",
        [[get(p, @"name") description] UTF8String] ?: "?",
        [[get(p, @"propertyClass") description] UTF8String] ?: "?",
        [[get(p, @"filterable") description] UTF8String] ?: "?",
        [[get(p, @"sortable") description] UTF8String] ?: "?",
        [[get(p, @"irrational") description] UTF8String] ?: "?");
    }
  }
  return 0;
}}
