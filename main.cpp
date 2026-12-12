#include <iostream>

#ifdef USE_WINAPI
    #include "gui/winapi/app.hpp"   // Объявление int runWinApiApp(int argc, char** argv);
#elif defined(USE_GTK)
    #include "gui/gtk/app.hpp"  // Объявление int runGtkApp(int argc, char** argv);
#else
    #error "Define USE_WINAPI or USE_GTK"
#endif

int main(int argc, char* argv[]) {
    #ifdef USE_WINAPI
        return pgr::exit_code(runWinApiApp(argc, argv));
    #elif defined(USE_GTK)
        return pgr::exit_code(runGtkApp(argc, argv));
    #endif
}