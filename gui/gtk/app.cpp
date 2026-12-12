#include "app.hpp"

#include <gtk/gtk.h>

static void activate(GtkApplication* app, gpointer user_data) {
    (void)user_data;
    
    GtkWidget* window = gtk_application_window_new(app);
    gtk_window_set_title(GTK_WINDOW(window), "GTK4 Window");
    gtk_window_set_default_size(GTK_WINDOW(window), 320, 240);
    gtk_window_present(GTK_WINDOW(window));
}

pgr::Result runGtkApp(int argc, char* argv[]) {
    GtkApplication* app = gtk_application_new("org.example.myapp", G_APPLICATION_DEFAULT_FLAGS);
    if (!app) return {pgr::Error::gui_init, 0};
    g_signal_connect(app, "activate", G_CALLBACK(activate), nullptr);
    int status = g_application_run(G_APPLICATION(app), argc, argv);
    g_object_unref(app);
    return {status == 0 ? pgr::Error::ok : pgr::Error::run, static_cast<std::uint32_t>(status)};
}