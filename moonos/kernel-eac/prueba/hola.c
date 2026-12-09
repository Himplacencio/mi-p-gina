// Módulo mínimo SIN firmar: el kernel EAC debe negarse a cargarlo.
#include <linux/module.h>
#include <linux/init.h>
static int __init hola_init(void) { pr_info("hola: cargado\n"); return 0; }
static void __exit hola_exit(void) { }
module_init(hola_init);
module_exit(hola_exit);
MODULE_LICENSE("GPL");
