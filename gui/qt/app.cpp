#include "app.hpp"

#include <QApplication>
#include <QWidget>

int runQtApp(int argc, char* argv[]) {
    QApplication app(argc, argv);

    QWidget window;
    window.resize(320, 240);
    window.setWindowTitle("Qt6 Window");
    window.show();

    return app.exec();
}