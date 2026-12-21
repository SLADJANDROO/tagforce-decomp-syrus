#ifndef TF1_TEST_LUALIB_H
#define TF1_TEST_LUALIB_H
#include "lua.h"
int luaopen_base(lua_State*);
int luaopen_math(lua_State*);
int luaopen_string(lua_State*);
int luaopen_table(lua_State*);
int luaopen_utf8(lua_State*);
#endif
