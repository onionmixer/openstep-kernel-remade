/*
 * driverkit/IOVGAShared.h - kernel-private header (plan 345, D030).
 *
 * Needed by the libDriver bus and display modules (plan 345) and earlier driverkit objects, whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/IOVGAShared.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#import <mach/boolean.h>
#import <bsd/dev/ev_types.h>

#if !defined(__Bounds__) && !defined(BINTREE_H)
#define __Bounds__
typedef struct { short minx, maxx, miny, maxy; } Bounds;
#endif
#if !defined(__Point__) && !defined(BINTREE_H)
#define __Point__
typedef struct { short x, y; } Point;
#endif

//
// Cursor and Window Server state data, occupying a slice of shared memory
// between the kernel and WindowServer.
//

#define CURSORWIDTH  16         /* width in pixels */
#define CURSORHEIGHT 16         /* height in pixels */

struct bm12Cursor {
    unsigned int image[4][16];
    unsigned int mask[4][16];
    unsigned int save[16];
};

struct bm18Cursor {
    unsigned char image[4][256];
    unsigned char mask[4][256];
    unsigned char save[256];
};

struct bm34Cursor {
    unsigned short image[4][256];
    unsigned short save[256];
};

struct bm38Cursor {
    unsigned int image[4][256];
    unsigned int save[256];
};

typedef struct {
    int frame;
    ev_lock_data_t cursorSema;	
    char cursorShow;
    char cursorObscured;
    char shieldFlag;
    char shielded;
    Bounds saveRect;
    Bounds shieldRect;
    Point cursorLoc;
    Bounds cursorRect;
    Bounds oldCursorRect;
    Bounds screenBounds;
    Point hotSpot[4];
    union {
	struct bm12Cursor bw;
	struct bm18Cursor bw8;
	struct bm34Cursor rgb;
	struct bm38Cursor rgb24;
    } cursor;
} VGAShmem_t;


//
// Get/Set parameters for the VGA device.  These include support
// for getting the frame buffer parameters, registering the frame buffer
// with the event system, and returning the registration token.
//
/* Valid parameters for getParameterInt */
#define VGA_FB_DIMENSIONS	"IO_Framebuffer_Dimensions"
typedef enum {
	VGA_FB_WIDTH,
	VGA_FB_HEIGHT,
	VGA_FB_ROWBYTES,
} kmFbDimensionIndices;
#define VGA_FB_DIMENSIONS_SIZE	(VGA_FB_ROWBYTES + 1)

#define VGA_FB_REGISTER	"IO_Framebuffer_Register"
#define VGA_FB_REGISTER_SIZE	1

/* Valid parameters for setParameterInt */
#define VGA_FB_UNREGISTER	"IO_Framebuffer_Unregister"
#define VGA_FB_UNREGISTER_SIZE	1

#define VGA_FB_SETDIMENSIONS	"IO_Framebuffer_SetDimensions"
#define VGA_FB_SETDIMENSIONS_SIZE (VGA_FB_ROWBYTES + 1)

#define VGA_FB_MAP		"IO_Framebuffer_Map"
#define VGA_FB_MAP_SIZE	1

#define VGA_FB_UNMAP		"IO_Framebuffer_Unmap"
#define VGA_FB_UNMAP_SIZE	1
