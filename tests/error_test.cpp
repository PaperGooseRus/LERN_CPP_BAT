#include "../core/error.hpp"
#include <type_traits>
#include <cassert>
static_assert(!std::is_convertible_v<int,pgr::Error>);
static_assert(!std::is_convertible_v<pgr::Error,int>);
static_assert(pgr::Result{}.ok());
int main(){ assert(pgr::exit_code({})==0); assert(pgr::exit_code({pgr::Error::gui_window,123})==21); }
