#ifndef TF1_TEST_LAUX_H
#define TF1_TEST_LAUX_H
#include "lua.h"
int luaL_error(lua_State*,const char*,...);
const char*luaL_checklstring(lua_State*,int,size_t*);
int luaL_loadbufferx(lua_State*,const char*,size_t,const char*,const char*);
void luaL_requiref(lua_State*,const char*,lua_CFunction,int);
int luaL_ref(lua_State*,int);
int luaL_newmetatable(lua_State*,const char*);
void *luaL_checkudata(lua_State*,int,const char*);
#define luaL_checkstring(L,n) luaL_checklstring(L,(n),NULL)
#endif
