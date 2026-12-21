/* Test-only declarations for the system liblua5.4.so.0 ABI.
 * PSP build uses official pinned Lua 5.4.9 headers, NOT these declarations.
 */
#ifndef TF1_TEST_LUA_H
#define TF1_TEST_LUA_H
#include <stddef.h>
typedef struct lua_State lua_State;
typedef struct lua_Debug lua_Debug;
typedef long long lua_Integer;
typedef int (*lua_CFunction)(lua_State *);
typedef void *(*lua_Alloc)(void *, void *, size_t, size_t);
typedef void (*lua_Hook)(lua_State *,lua_Debug *);
#define LUA_VERSION "Lua 5.4"
#define LUA_OK 0
#define LUA_REGISTRYINDEX (-1001000)
#define LUA_MASKCOUNT 8
#define LUA_TNIL 0
#define LUA_TBOOLEAN 1
#define LUA_TSTRING 4
#define LUA_TTABLE 5
#define LUA_TFUNCTION 6
#define LUA_MATHLIBNAME "math"
#define LUA_STRLIBNAME "string"
#define LUA_TABLIBNAME "table"
#define LUA_UTF8LIBNAME "utf8"
lua_State *lua_newstate(lua_Alloc,void*);
void lua_close(lua_State*);
int lua_gettop(lua_State*);
size_t lua_rawlen(lua_State*,int);
void lua_settop(lua_State*,int);
void lua_createtable(lua_State*,int,int);
void *lua_newuserdatauv(lua_State*,size_t,int);
int lua_setmetatable(lua_State*,int);
int lua_getglobal(lua_State*,const char*);
void lua_setfield(lua_State*,int,const char*);
int lua_getfield(lua_State*,int,const char*);
void lua_settable(lua_State*,int);
int lua_rawgeti(lua_State*,int,lua_Integer);
void lua_rawseti(lua_State*,int,lua_Integer);
void lua_pushnil(lua_State*);
void lua_pushvalue(lua_State*,int);
void lua_pushinteger(lua_State*,lua_Integer);
void lua_pushboolean(lua_State*,int);
const char *lua_pushstring(lua_State*,const char*);
int lua_toboolean(lua_State*,int);
void lua_pushcclosure(lua_State*,lua_CFunction,int);
void lua_rotate(lua_State*,int,int);
int lua_next(lua_State*,int);
int lua_type(lua_State*,int);
int lua_rawequal(lua_State*,int,int);
int lua_isinteger(lua_State*,int);
lua_Integer lua_tointegerx(lua_State*,int,int*);
const char*lua_tolstring(lua_State*,int,size_t*);
const char*lua_setupvalue(lua_State*,int,int);
int lua_pcallk(lua_State*,int,int,int,long long,lua_CFunction);
int lua_sethook(lua_State*,lua_Hook,int,int);
#define lua_pop(L,n) lua_settop(L,-(n)-1)
#define lua_newtable(L) lua_createtable(L,0,0)
#define lua_insert(L,i) lua_rotate(L,(i),1)
#define lua_remove(L,i) (lua_rotate(L,(i),-1),lua_pop(L,1))
#define lua_pushcfunction(L,f) lua_pushcclosure(L,(f),0)
#define lua_tointeger(L,i) lua_tointegerx(L,(i),NULL)
#define lua_tostring(L,i) lua_tolstring(L,(i),NULL)
#define lua_isboolean(L,i) (lua_type(L,(i))==LUA_TBOOLEAN)
#define lua_isnil(L,i) (lua_type(L,(i))==LUA_TNIL)
#define lua_istable(L,i) (lua_type(L,(i))==LUA_TTABLE)
#define lua_isfunction(L,i) (lua_type(L,(i))==LUA_TFUNCTION)
#define lua_pcall(L,a,b,c) lua_pcallk(L,(a),(b),(c),0,NULL)
#endif
