#include <iostream>

#ifdef USE_QT
    #include "gui/qt/app.hpp"   // Объявление int runQtApp(int argc, char** argv);
#elif defined(USE_GTK)
    #include "gui/gtk/app.hpp"  // Объявление int runGtkApp(int argc, char** argv);
#else
    #error "Define USE_QT or USE_GTK"
#endif

int main(int argc, char* argv[]) {
    #ifdef USE_QT
        return runQtApp(argc, argv);
    #elif defined(USE_GTK)
        return runGtkApp(argc, argv);
    #endif
}