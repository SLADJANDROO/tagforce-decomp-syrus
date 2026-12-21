#include "tf1_fusion_observer.h"

const Tf1FobsSite tf1_fobs_sites[TF1_FOBS_SITE_COUNT] = {
    {0x0001E2C4u,0x00049E40u,0x00003021u,3u},
    {0x0001E3CCu,0x00049E40u,0x3045FFFFu,3u},
    {0x0001E890u,0x00049E40u,0x304501FFu,3u},
    {0x0001EE20u,0x00049E40u,0x3045FFFFu,3u},
    {0x0001EF1Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x0001F20Cu,0x00049E40u,0x304501FFu,3u},
    {0x0001F2D8u,0x00049E40u,0x304501FFu,3u},
    {0x000200A0u,0x00049E40u,0x304501FFu,3u},
    {0x000209E0u,0x00049E40u,0x3045FFFFu,3u},
    {0x00020B2Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x00020CB8u,0x00049E40u,0x3045FFFFu,3u},
    {0x00020DE0u,0x00049E40u,0x3045FFFFu,3u},
    {0x00020EF4u,0x00049E40u,0x304501FFu,3u},
    {0x00020FF4u,0x00049E40u,0x3045FFFFu,3u},
    {0x000210E8u,0x00049E40u,0x3045FFFFu,3u},
    {0x000211CCu,0x00049E40u,0x3045FFFFu,3u},
    {0x000318B8u,0x00049E40u,0x00003021u,3u},
    {0x00032A54u,0x00049E40u,0x00002821u,3u},
    {0x00034658u,0x00049E40u,0x38460001u,3u},
    {0x00034758u,0x00049E40u,0x38460001u,3u},
    {0x00034848u,0x00049E40u,0x38460001u,3u},
    {0x00034E30u,0x00049E40u,0x3045FFFFu,3u},
    {0x00034F14u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003570Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x000357F4u,0x00049E40u,0x3045FFFFu,3u},
    {0x00035DE8u,0x00049E40u,0x3045FFFFu,3u},
    {0x00035F40u,0x00049E40u,0x00622025u,3u},
    {0x00035FA4u,0x00049E40u,0x00622025u,3u},
    {0x00036464u,0x00049E40u,0x00622025u,3u},
    {0x0003672Cu,0x00049E40u,0x00003021u,3u},
    {0x00036800u,0x00049E40u,0x00003021u,3u},
    {0x0003687Cu,0x00049E40u,0x00003021u,3u},
    {0x00036BACu,0x00049E40u,0x00003021u,3u},
    {0x00036D30u,0x00049E40u,0x00003021u,3u},
    {0x00036F6Cu,0x00049E40u,0x00003021u,3u},
    {0x000370A8u,0x00049E40u,0x02203021u,3u},
    {0x00037FECu,0x00049E40u,0x00432025u,3u},
    {0x00038220u,0x00049E40u,0x3045FFFFu,3u},
    {0x00038794u,0x00049E40u,0x00432025u,3u},
    {0x00038A14u,0x00049E40u,0x3045FFFFu,3u},
    {0x00039280u,0x00049E40u,0x3046FFFFu,3u},
    {0x00039364u,0x00049E40u,0x00432025u,3u},
    {0x000393F0u,0x00049E40u,0x00432025u,3u},
    {0x000394B4u,0x00049E40u,0x00432025u,3u},
    {0x00039504u,0x00049E40u,0x00003021u,3u},
    {0x00039644u,0x00049E40u,0x3045FFFFu,3u},
    {0x000397BCu,0x00049E40u,0x3045FFFFu,3u},
    {0x000398ECu,0x00049E40u,0x3046FFFFu,3u},
    {0x000399D0u,0x00049E40u,0x00432025u,3u},
    {0x00039A60u,0x00049E40u,0x00432025u,3u},
    {0x0003A180u,0x00049E40u,0x00003021u,3u},
    {0x0003A28Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x0003A5F8u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003AC78u,0x00049E40u,0x00003021u,3u},
    {0x0003AD84u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003AE00u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003AE7Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x0003B10Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x0003B258u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003B390u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003B4E0u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003B5B4u,0x00049E40u,0x00003021u,3u},
    {0x0003B76Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x0003B840u,0x00049E40u,0x00002821u,3u},
    {0x0003B8ECu,0x00049E40u,0x02003021u,3u},
    {0x0003BA1Cu,0x00049E40u,0x00003021u,3u},
    {0x0003BAF4u,0x00049E40u,0x00003021u,3u},
    {0x0003BD80u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003C048u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003C8C8u,0x00049E40u,0x00003021u,3u},
    {0x0003CB84u,0x00049E40u,0x00622025u,3u},
    {0x0003CC64u,0x00049E40u,0x00003021u,3u},
    {0x0003CDE8u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003CFA8u,0x00049E40u,0x00822025u,3u},
    {0x0003E770u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003EB48u,0x000219D8u,0x3C08151Eu,2u},
    {0x0003EDC4u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003EF00u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003F0A0u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003F18Cu,0x00049E40u,0x00002821u,3u},
    {0x0003F208u,0x00049E40u,0x00002821u,3u},
    {0x0003F45Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x0003F5D0u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003FA18u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003FBFCu,0x00049E40u,0x00003021u,3u},
    {0x0003FEB0u,0x00049E40u,0x3045FFFFu,3u},
    {0x0003FF94u,0x00049E40u,0x00003021u,3u},
    {0x00040324u,0x00049E40u,0x3045FFFFu,3u},
    {0x00049EA8u,0x00049BB0u,0x00002021u,4u},
    {0x0004A0A0u,0x00049BB0u,0x00432825u,4u},
    {0x0004A14Cu,0x00049BB0u,0x00432825u,4u},
    {0x0004A348u,0x00049BB0u,0x00432825u,4u},
    {0x0004A3F4u,0x00049BB0u,0x00432825u,4u},
    {0x0004B768u,0x00049BB0u,0x02403821u,4u},
    {0x0004B814u,0x00049BB0u,0x02403821u,4u},
    {0x0004B8B0u,0x00049BB0u,0x02403821u,4u},
    {0x0004D654u,0x00049E40u,0x3045FFFFu,3u},
    {0x0004D6A4u,0x00049E40u,0x3045FFFFu,3u},
    {0x0004DA10u,0x00049E40u,0x3045FFFFu,3u},
    {0x0004DB1Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x0004E108u,0x0004DE54u,0x00000000u,5u},
    {0x0007832Cu,0x00021BE4u,0x24060001u,1u},
    {0x0007A634u,0x00021BE4u,0x24450120u,1u},
    {0x0007AB3Cu,0x00021BE4u,0x00C03821u,1u},
    {0x0007B9CCu,0x00021BE4u,0x24060001u,1u},
    {0x0007C158u,0x000219D8u,0x00004021u,2u},
    {0x0007C180u,0x00021BE4u,0x00003821u,1u},
    {0x0007E950u,0x000219D8u,0x00C04021u,2u},
    {0x0007ED8Cu,0x000219D8u,0x24080020u,2u},
    {0x0007F100u,0x000219D8u,0x00C04021u,2u},
    {0x0007FA98u,0x000219D8u,0x00C04021u,2u},
    {0x0007FEF4u,0x00021BE4u,0x00003821u,1u},
    {0x00082308u,0x00021BE4u,0x02002021u,1u},
    {0x000826E4u,0x00021BE4u,0x24060001u,1u},
    {0x0008270Cu,0x00021BE4u,0x24060001u,1u},
    {0x00082734u,0x000219D8u,0x00004021u,2u},
    {0x0008275Cu,0x000219D8u,0x00004021u,2u},
    {0x00082A34u,0x000219D8u,0x244503A0u,2u},
    {0x00082A84u,0x000219D8u,0x244503A0u,2u},
    {0x00083198u,0x000219D8u,0x24450120u,2u},
    {0x000836E0u,0x000219D8u,0x00004021u,2u},
    {0x00083DC4u,0x00021BE4u,0x34470020u,1u},
    {0x00083DFCu,0x000219D8u,0x24070001u,2u},
    {0x00083E20u,0x000219D8u,0x00C03821u,2u},
    {0x00084494u,0x000219D8u,0x00004021u,2u},
    {0x00084C70u,0x000219D8u,0x24080020u,2u},
    {0x000857A4u,0x00021BE4u,0x00023C00u,1u},
    {0x00085CB8u,0x00021BE4u,0x24450710u,1u},
    {0x00086218u,0x000219D8u,0x24450710u,2u},
    {0x00086D14u,0x00021BE4u,0x00003821u,1u},
    {0x00087340u,0x000219D8u,0x00C04021u,2u},
    {0x000876A8u,0x00021BE4u,0x24070020u,1u},
    {0x00087C1Cu,0x00021BE4u,0x00023C00u,1u},
    {0x000883FCu,0x00021BE4u,0x24450710u,1u},
    {0x00088FD8u,0x00021BE4u,0x24070020u,1u},
    {0x0008A6B4u,0x00021BE4u,0x00003821u,1u},
    {0x0008A994u,0x00021BE4u,0x24450030u,1u},
    {0x0008AE88u,0x00021BE4u,0x00023C00u,1u},
    {0x0008B18Cu,0x00021BE4u,0x24450710u,1u},
    {0x0008BF24u,0x00021BE4u,0x24450710u,1u},
    {0x0008C7BCu,0x00021BE4u,0x24450120u,1u},
    {0x0008D850u,0x00021BE4u,0x24070020u,1u},
    {0x0008D950u,0x000219D8u,0x00C03821u,2u},
    {0x0008E040u,0x00021BE4u,0x00003821u,1u},
    {0x0008F35Cu,0x00021BE4u,0x24450710u,1u},
    {0x0008FAF4u,0x000219D8u,0x34480001u,2u},
    {0x000902B0u,0x00021BE4u,0x24450120u,1u},
    {0x0009055Cu,0x00021BE4u,0x00023C00u,1u},
    {0x00090DC0u,0x00021BE4u,0x00003821u,1u},
    {0x000917F8u,0x000219D8u,0x00004021u,2u},
    {0x00091D78u,0x00021BE4u,0x24060001u,1u},
    {0x00092638u,0x00021BE4u,0x24450030u,1u},
    {0x00092B70u,0x00021BE4u,0x24060001u,1u},
    {0x00092EF0u,0x000219D8u,0x00004021u,2u},
    {0x00093928u,0x000219D8u,0x00C04021u,2u},
    {0x00093D14u,0x00021BE4u,0x24060001u,1u},
    {0x00093DF8u,0x00021BE4u,0x24450710u,1u},
    {0x000946F8u,0x000219D8u,0x34480001u,2u},
    {0x00094A8Cu,0x00021BE4u,0x24450120u,1u},
    {0x0009518Cu,0x00021BE4u,0x24060001u,1u},
    {0x00095834u,0x00021BE4u,0x24450120u,1u},
    {0x00095E00u,0x000219D8u,0x24450A80u,2u},
    {0x00096878u,0x00021BE4u,0x24450A80u,1u},
    {0x00097420u,0x00021BE4u,0x00003821u,1u},
    {0x00097764u,0x00021BE4u,0x24450120u,1u},
    {0x000981A8u,0x00021BE4u,0x00003821u,1u},
    {0x00098B6Cu,0x00021BE4u,0x24450710u,1u},
    {0x00098E9Cu,0x000219D8u,0x24450710u,2u},
    {0x000993DCu,0x00021BE4u,0x244503A0u,1u},
    {0x000999E8u,0x00049E40u,0x3045FFFFu,3u},
    {0x00099C04u,0x00021BE4u,0x00023C00u,1u},
    {0x0009A464u,0x00021BE4u,0x00023C00u,1u},
    {0x0009A608u,0x00021BE4u,0x24450120u,1u},
    {0x0009A960u,0x00021BE4u,0x24450120u,1u},
    {0x0009AF48u,0x00021BE4u,0x00023C00u,1u},
    {0x0009B484u,0x000219D8u,0x00C04021u,2u},
    {0x0009B680u,0x000219D8u,0x00003821u,2u},
    {0x0009CD60u,0x00021BE4u,0x244503A0u,1u},
    {0x0009CF44u,0x00021BE4u,0x24450620u,1u},
    {0x0009D0A4u,0x00021BE4u,0x00023C00u,1u},
    {0x0009D8A8u,0x00021BE4u,0x24450120u,1u},
    {0x0009E54Cu,0x00021BE4u,0x24450710u,1u},
    {0x0009E5ACu,0x00021BE4u,0x24450120u,1u},
    {0x0009EAE8u,0x00021BE4u,0x24450120u,1u},
    {0x0009EE10u,0x00021BE4u,0x24060001u,1u},
    {0x0009F518u,0x00021BE4u,0x24450120u,1u},
    {0x0009F770u,0x00021BE4u,0x244503A0u,1u},
    {0x0009FCA0u,0x00021BE4u,0x24060001u,1u},
    {0x000A1934u,0x00021BE4u,0x24450620u,1u},
    {0x000A2C9Cu,0x00021BE4u,0x34470001u,1u},
    {0x000ACC34u,0x00021BE4u,0x24450120u,1u},
    {0x000B90E8u,0x00049E40u,0x3065FFFFu,3u},
    {0x000B93A8u,0x00049E40u,0x3045FFFFu,3u},
    {0x000B98D4u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BA624u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BACCCu,0x00049E40u,0x3045FFFFu,3u},
    {0x000BBFFCu,0x00049E40u,0x3045FFFFu,3u},
    {0x000BC708u,0x00049E40u,0x00002821u,3u},
    {0x000BC840u,0x00049E40u,0x3065FFFFu,3u},
    {0x000BDA1Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x000BDB0Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x000BDBC8u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BDC4Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x000BDCACu,0x00049E40u,0x00002821u,3u},
    {0x000BDD74u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BDE08u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BDF00u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BE0A4u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BE170u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BE708u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BE788u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BE8B8u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BEA04u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BEAB8u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BEB68u,0x00049E40u,0x00003021u,3u},
    {0x000BEF28u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BF20Cu,0x00049E40u,0x00622025u,3u},
    {0x000BFCD0u,0x00049E40u,0x00002821u,3u},
    {0x000BFD94u,0x00049E40u,0x3045FFFFu,3u},
    {0x000BFE58u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C014Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x000C1A6Cu,0x00049E40u,0x02C23025u,3u},
    {0x000C2388u,0x00049E40u,0x304501FFu,3u},
    {0x000C27DCu,0x00049E40u,0x304501FFu,3u},
    {0x000C2854u,0x00049E40u,0x304501FFu,3u},
    {0x000C291Cu,0x00049E40u,0x304501FFu,3u},
    {0x000C2E20u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C3628u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C3DF0u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C43C4u,0x00049E40u,0x00622025u,3u},
    {0x000C513Cu,0x00049E40u,0x00003021u,3u},
    {0x000C55C4u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C643Cu,0x00049E40u,0x33C5FFFFu,3u},
    {0x000C6514u,0x00049E40u,0x33C5FFFFu,3u},
    {0x000C6580u,0x00049E40u,0x00432025u,3u},
    {0x000C669Cu,0x00049E40u,0x3045FFFFu,3u},
    {0x000C67A4u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C68ACu,0x00049E40u,0x3045FFFFu,3u},
    {0x000C6A04u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C6AF0u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C6B64u,0x00049E40u,0x00622025u,3u},
    {0x000C6C70u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C6D10u,0x00049E40u,0x3045FFFFu,3u},
    {0x000C7768u,0x00049E40u,0x00432025u,3u},
    {0x000C77BCu,0x00049E40u,0x00432025u,3u},
    {0x000EFF1Cu,0x00049BB0u,0x00E23825u,4u},
    {0x000F1440u,0x000219D8u,0x00004021u,2u},
    {0x000F3084u,0x00021BE4u,0x24060001u,1u},
    {0x000F3474u,0x000219D8u,0x00C32023u,2u},
    {0x000F39FCu,0x00021BE4u,0x00023C00u,1u},
    {0x000F4214u,0x00021BE4u,0x24060001u,1u},
    {0x000F4678u,0x00021BE4u,0x24450120u,1u},
    {0x000F49A8u,0x00021BE4u,0x24060001u,1u},
    {0x000F4C18u,0x00021BE4u,0x24060001u,1u},
    {0x000F4D8Cu,0x00021BE4u,0x24450120u,1u},
    {0x000F4EC0u,0x00021BE4u,0x24450120u,1u},
    {0x000F53ACu,0x00021BE4u,0x00023C00u,1u},
    {0x000F5E00u,0x000219D8u,0x00004021u,2u},
    {0x000F6204u,0x00021BE4u,0x24060001u,1u},
};

/* 5G10.10: narrow, reverse-engineered CALLSITE probe. These four sites
 * are original EU direct-JAL xrefs (not claims of successful Summons).
 * The complete 259-site observer remains available behind a build flag. */
int tf1_fobs_site_is_active(unsigned index) {
    if (index>=TF1_FOBS_SITE_COUNT) return 0;
#ifdef TF1_FOBS_SUMMON_ROUTE
    switch (tf1_fobs_sites[index].offset) {
    case 0xA1934u: /* Polymerization-like request producer */
    case 0x200A0u: /* native eligibility check */
    case 0x49EA8u: /* effect-context construction */
    case 0x4E108u: /* pending context queue advancement */
        return 1;
    default: return 0;
    }
#else
    return 1;
#endif
}
unsigned tf1_fobs_active_site_count(void) {
    unsigned i,n=0;
    for (i=0;i<TF1_FOBS_SITE_COUNT;++i) n+=(unsigned)tf1_fobs_site_is_active(i);
    return n;
}

/* All callsites must contain the expected original JAL and its unmodified
 * delay slot. Refuse the entire probe on ANY deviation. */
int tf1_fobs_validate(const uint32_t *text, size_t bytes, uintptr_t base,
                      unsigned index, uintptr_t wrapper,
                      uint32_t *original, uint32_t *replacement)
{
    const Tf1FobsSite *s;
    uint32_t vanilla, patched, found;
    if (!text || !base || !wrapper || !original || !replacement ||
        index >= TF1_FOBS_SITE_COUNT || (base & 3u) || (wrapper & 3u)) return -1;
    s = &tf1_fobs_sites[index];
    if (bytes < (size_t)s->offset + 8u ||
        ((base + s->offset + 4u) & 0xF0000000u) != (wrapper & 0xF0000000u)) return -2;
    vanilla = 0x0C000000u |
        (((uint32_t)(base + s->callee) >> 2) & 0x03FFFFFFu);
    patched = 0x0C000000u | (((uint32_t)wrapper >> 2) & 0x03FFFFFFu);
    *original = vanilla;
    *replacement = patched;
    if (text[s->offset/4u + 1u] != s->expected_delay) return -3;
    found = text[s->offset/4u];
    return found == vanilla ? 0 : (found == patched ? 1 : -4);
}

#ifdef TF1_FUSION_OBSERVER
#include <pspkernel.h>
#include <pspintrman.h>

#define TF1_FOBS_RING 256u
#define TF1_FOBS_FIRST 20u
#define TF1_FOBS_SUMMARY_TICKS 200u

volatile uint32_t g_tf1_fobs_target_1, g_tf1_fobs_target_2;
volatile uint32_t g_tf1_fobs_target_3, g_tf1_fobs_target_4;
volatile uint32_t g_tf1_fobs_target_5;
extern void tf1_fobs_wrapper_1(void);
extern void tf1_fobs_wrapper_2(void);
extern void tf1_fobs_wrapper_3(void);
extern void tf1_fobs_wrapper_4(void);
extern void tf1_fobs_wrapper_5(void);

static Tf1FobsRecord s_ring[TF1_FOBS_RING];
static uint32_t s_hit_site[TF1_FOBS_SITE_COUNT];
static uint32_t s_calls[TF1_FOBS_STAGE_COUNT];
static uint32_t s_sampled[TF1_FOBS_STAGE_COUNT];
static uint32_t s_unknown_caller, s_drop, s_seq, s_gen;
static uint32_t s_last_summary[TF1_FOBS_STAGE_COUNT], s_ticks;
static unsigned s_read, s_write;
static uintptr_t s_base;
static volatile unsigned s_installed;

static int find_site(uint32_t pc_offset)
{
    unsigned lo=0, hi=TF1_FOBS_SITE_COUNT;
    while (lo < hi) {
        unsigned mid = lo + (hi - lo) / 2u;
        if (tf1_fobs_sites[mid].offset < pc_offset) lo=mid+1u;
        else hi=mid;
    }
    return lo < TF1_FOBS_SITE_COUNT && tf1_fobs_sites[lo].offset == pc_offset
        ? (int)lo : -1;
}

/* No file I/O, Lua, game API, or console logging inside hooked calls.
 * Count EVERY call, independently of sampling, ring capacity or stage window.
 * MIPS JAL return address = text_base + callsite + 8. */
void tf1_fobs_record(uint32_t stage, const Tf1FobsFrame *f)
{
    unsigned irq, next, idx;
    uint32_t hits, offset;
    Tf1FobsRecord *r;
    int site;
    if (!f || stage < 1u || stage > TF1_FOBS_STAGE_COUNT || !s_installed) return;
    irq = sceKernelCpuSuspendIntr();
    idx = stage-1u;
    hits = ++s_calls[idx];
    offset = f->ra >= s_base + 8u ? (uint32_t)(f->ra - s_base - 8u) : 0xFFFFFFFFu;
    site = find_site(offset);
    if (site >= 0 && tf1_fobs_sites[site].stage == stage) ++s_hit_site[site];
    else ++s_unknown_caller;
    /* Stage-specific sampling, not event-filtered: always preserve the first
     * twenty per stage, periodic samples thereafter, plus Polymerization. */
#ifdef TF1_FOBS_SUMMON_ROUTE
    /* Four-site mode: keep early events and one in eight thereafter.
     * Diagnostic only: any gap in sampled events forbids event-count claims. */
    if (!(hits <= 64u || (hits & 7u) == 0u)) {
#else
    if (!(hits <= TF1_FOBS_FIRST || (hits & 63u) == 0u ||
          (stage == 1u && offset == 0xA1934u))) {
#endif
        sceKernelCpuResumeIntr(irq);
        return;
    }
    ++s_sampled[idx];
    next = (s_write + 1u) & (TF1_FOBS_RING - 1u);
    if (next == s_read) {
        ++s_drop;
    } else {
        r=&s_ring[s_write];
        r->seq=++s_seq;
        r->generation=s_gen;
        r->stage=stage;
        r->site_offset=offset;
        r->ra=f->ra;
        r->a0=f->a0; r->a1=f->a1;
        r->a2=f->a2; r->a3=f->a3;
        r->t0=f->t0; r->t1=f->t1;
        r->s0=f->s0; r->s1=f->s1; r->s2=f->s2;
        s_write=next;
    }
    sceKernelCpuResumeIntr(irq);
}

static void print_summary(void)
{
    uint32_t c[5], sampled[5], drop, unknown;
    uint32_t site_hits[TF1_FOBS_SITE_COUNT];
    unsigned irq = sceKernelCpuSuspendIntr();
    unsigned j;
    for (j=0; j<TF1_FOBS_STAGE_COUNT; ++j) {
        c[j]=s_calls[j]; sampled[j]=s_sampled[j];
        s_last_summary[j]=c[j];
    }
    drop=s_drop; unknown=s_unknown_caller;
    for(j=0;j<TF1_FOBS_SITE_COUNT;++j) site_hits[j]=s_hit_site[j];
    sceKernelCpuResumeIntr(irq);
#ifdef TF1_FOBS_SUMMON_ROUTE
    /* PPSSPP's printf bridge supports small ordinary-decimal arg lists more
     * reliably than 7-argument or padded-hex format strings. */
    sceKernelPrintf("[TF1ROUTE] totals_request=%u totals_prepare=%u\n",(unsigned)c[0],(unsigned)c[1]);
    sceKernelPrintf("[TF1ROUTE] totals_filter=%u totals_build=%u\n",(unsigned)c[2],(unsigned)c[3]);
    sceKernelPrintf("[TF1ROUTE] totals_drain=%u dropped=%u\n",(unsigned)c[4],(unsigned)drop);
    sceKernelPrintf("[TF1ROUTE] unknown=%u sampled=%u\n",(unsigned)unknown,
                    (unsigned)(sampled[0]+sampled[1]+sampled[2]+sampled[3]+sampled[4]));
#else
    sceKernelPrintf("[TF1OBS3] totals req=%u prep=%u filter=%u build=%u drain=%u drop=%u unknown=%u\n",
        (unsigned)c[0], (unsigned)c[1], (unsigned)c[2],
        (unsigned)c[3], (unsigned)c[4], (unsigned)drop, (unsigned)unknown);
    sceKernelPrintf("[TF1OBS3] samples req=%u prep=%u filter=%u build=%u drain=%u\n",
        (unsigned)sampled[0], (unsigned)sampled[1], (unsigned)sampled[2],
        (unsigned)sampled[3], (unsigned)sampled[4]);
#endif
    /* One active caller with the highest hit count per stage. All caller
     * totals are exact, even when the ring samples are dropped or throttled. */
    for(j=1u;j<=TF1_FOBS_STAGE_COUNT;++j) {
        unsigned k,top=TF1_FOBS_SITE_COUNT;
        for(k=0u;k<TF1_FOBS_SITE_COUNT;++k)
            if(tf1_fobs_sites[k].stage==j && site_hits[k] &&
                (top==TF1_FOBS_SITE_COUNT || site_hits[k]>site_hits[top])) top=k;
        if(top<TF1_FOBS_SITE_COUNT) {
#ifdef TF1_FOBS_SUMMON_ROUTE
            sceKernelPrintf("[TF1ROUTE] top_stage=%u site=%u\n",j,(unsigned)tf1_fobs_sites[top].offset);
            sceKernelPrintf("[TF1ROUTE] top_stage_calls=%u count=%u\n",j,(unsigned)site_hits[top]);
#else
            sceKernelPrintf("[TF1OBS3] top stage=%u site=%06X calls=%u\n",
                j,(unsigned)tf1_fobs_sites[top].offset,(unsigned)site_hits[top]);
#endif
        }
    }
}

void tf1_fobs_worker_tick(void)
{
    unsigned i;
    for(i=0; i<12u; ++i) {
        Tf1FobsRecord r;
        unsigned irq=sceKernelCpuSuspendIntr();
        if (s_read==s_write) {
            sceKernelCpuResumeIntr(irq);
            break;
        }
        r=s_ring[s_read];
        s_read=(s_read+1u)&(TF1_FOBS_RING-1u);
        sceKernelCpuResumeIntr(irq);
#ifdef TF1_FOBS_SUMMON_ROUTE
        sceKernelPrintf("[TF1ROUTE] seq=%u stage=%u\n",(unsigned)r.seq,(unsigned)r.stage);
        sceKernelPrintf("[TF1ROUTE] site=%u generation=%u\n",(unsigned)r.site_offset,(unsigned)r.generation);
        sceKernelPrintf("[TF1ROUTE] a0=%u a1=%u\n",(unsigned)r.a0,(unsigned)r.a1);
        sceKernelPrintf("[TF1ROUTE] a2=%u a3=%u\n",(unsigned)r.a2,(unsigned)r.a3);
        sceKernelPrintf("[TF1ROUTE] t0=%u t1=%u\n",(unsigned)r.t0,(unsigned)r.t1);
        sceKernelPrintf("[TF1ROUTE] s0=%u s1=%u\n",(unsigned)r.s0,(unsigned)r.s1);
        sceKernelPrintf("[TF1ROUTE] s2=%u ra=%u\n",(unsigned)r.s2,(unsigned)r.ra);
#else
        sceKernelPrintf("[TF1OBS3] hit gen=%u seq=%u stage=%u site=%06X ra=%08X a0=%08X a1=%08X a2=%08X a3=%08X\n",
            (unsigned)r.generation,(unsigned)r.seq,(unsigned)r.stage,
            (unsigned)r.site_offset,(unsigned)r.ra,(unsigned)r.a0,
            (unsigned)r.a1,(unsigned)r.a2,(unsigned)r.a3);
        sceKernelPrintf("[TF1OBS3] extra seq=%u t0=%08X t1=%08X s0=%08X s1=%08X s2=%08X\n",
            (unsigned)r.seq,(unsigned)r.t0,(unsigned)r.t1,
            (unsigned)r.s0,(unsigned)r.s1,(unsigned)r.s2);
#endif
    }
    if (++s_ticks >= TF1_FOBS_SUMMARY_TICKS) {
        unsigned changed=0, irq, j;
        s_ticks=0;
        irq=sceKernelCpuSuspendIntr();
        for(j=0;j<TF1_FOBS_STAGE_COUNT;++j)
            if(s_calls[j]!=s_last_summary[j]) changed=1;
        sceKernelCpuResumeIntr(irq);
        if(changed) print_summary();
    }
}

int tf1_fobs_install(uintptr_t base, uint32_t size)
{
    uint32_t old[TF1_FOBS_SITE_COUNT], patch[TF1_FOBS_SITE_COUNT];
    volatile uint32_t *at[TF1_FOBS_SITE_COUNT];
    const uintptr_t wrappers[TF1_FOBS_STAGE_COUNT] = {
        (uintptr_t)&tf1_fobs_wrapper_1,(uintptr_t)&tf1_fobs_wrapper_2,
        (uintptr_t)&tf1_fobs_wrapper_3,(uintptr_t)&tf1_fobs_wrapper_4,
        (uintptr_t)&tf1_fobs_wrapper_5
    };
    const uint32_t native_targets[TF1_FOBS_STAGE_COUNT] = {
        0x21BE4u,0x219D8u,0x49E40u,0x49BB0u,0x4DE54u
    };
    unsigned i,irq;
    int status;
    if (s_installed) return -10;
#ifdef TF1_FOBS_SUMMON_ROUTE
    if (!base || size < 0xA193Cu || tf1_fobs_active_site_count()!=4u) return -1;
#else
    if (!base || size < 0xFE1B4u) return -1;
#endif
    irq=sceKernelCpuSuspendIntr();
    for(i=0;i<TF1_FOBS_SITE_COUNT;++i) {
        const Tf1FobsSite *s=&tf1_fobs_sites[i];
        if (!tf1_fobs_site_is_active(i)) {at[i]=NULL;continue;}
        status=tf1_fobs_validate((const uint32_t *)base,size,base,i,
            wrappers[s->stage-1u],&old[i],&patch[i]);
        if(status!=0) {
            sceKernelCpuResumeIntr(irq);
            return -20-(int)i*10+status;
        }
        at[i]=(volatile uint32_t *)(base+s->offset);
    }
    g_tf1_fobs_target_1=base+native_targets[0];
    g_tf1_fobs_target_2=base+native_targets[1];
    g_tf1_fobs_target_3=base+native_targets[2];
    g_tf1_fobs_target_4=base+native_targets[3];
    g_tf1_fobs_target_5=base+native_targets[4];
    s_base=base;
    s_read=s_write=0u;
    s_drop=s_seq=s_unknown_caller=s_ticks=0u;
    for(i=0;i<TF1_FOBS_STAGE_COUNT;++i)
        s_calls[i]=s_sampled[i]=s_last_summary[i]=0u;
    for(i=0;i<TF1_FOBS_SITE_COUNT;++i) s_hit_site[i]=0u;
    ++s_gen;
    s_installed=1u;
    for(i=0;i<TF1_FOBS_SITE_COUNT;++i) if(at[i]) *at[i]=patch[i];
    sceKernelDcacheWritebackInvalidateAll();
    sceKernelIcacheInvalidateAll();
    for(i=0;i<TF1_FOBS_SITE_COUNT;++i)
        if(at[i] && *at[i]!=patch[i]) {
            unsigned j;
            for(j=0;j<TF1_FOBS_SITE_COUNT;++j) if(at[j]) *at[j]=old[j];
            sceKernelDcacheWritebackInvalidateAll();
            sceKernelIcacheInvalidateAll();
            s_installed=0u;
            sceKernelCpuResumeIntr(irq);
            return -50-(int)i;
        }
    sceKernelCpuResumeIntr(irq);
    return 0;
}

void tf1_fobs_forget(void)
{
    /* Called after module unload. Print pending totals from worker context;
     * per-generation counters persist until next installation. */
    if(s_installed) print_summary();
    s_installed=0u;
}
#endif
