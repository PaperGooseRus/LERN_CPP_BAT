#pragma once
#include <cstdint>
#include <cstdio>
namespace pgr {
enum class Error : std::uint8_t { ok=0, arguments=1, config=2, dependency=3, build=4, link=5, run=6, test=7, git=8, io=9, state=10, report=11, internal=12, gui_init=20, gui_window=21, gui_loop=22 };
struct [[nodiscard]] Result {
    Error code{Error::ok};
    std::uint32_t native{};
    [[nodiscard]] constexpr bool ok() const noexcept { return code == Error::ok; }
};
inline int exit_code(Result r) noexcept {
    if (!r.ok()) std::fprintf(stderr,"PGR error=%u native=%u\n",static_cast<unsigned>(r.code),static_cast<unsigned>(r.native));
    return static_cast<int>(r.code);
}
}
