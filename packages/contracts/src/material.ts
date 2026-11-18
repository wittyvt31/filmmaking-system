import { z } from 'zod';
import { AssetVersionReferenceSchema, StableIdSchema } from './identifiers.js';
import { UnitColorSchema } from './shared-internal.js';
import { MotionInterpolationSchema } from './skeletal-motion.js';

const fraction = z.number().min(0).max(1);
const frame = z.number().int().nonnegative().safe();
const TextureSchema = z
  .object({
    asset: AssetVersionReferenceSchema,
    scale: z.number().positive().max(1000).optional(),
  })
  .strict();

const MaterialColorKeySchema = z
  .object({
    frame,
    value: UnitColorSchema,
    interpolation: MotionInterpolationSchema.default('linear'),
  })
  .strict();

const MaterialOpacityKeySchema = z
  .object({
    frame,
    value: fraction,
    interpolation: MotionInterpolationSchema.default('linear'),
  })
  .strict();

const MaterialEmissionKeySchema = z
  .object({
    frame,
    color: UnitColorSchema,
    strength: z.number().min(0).max(1000),
    interpolation: MotionInterpolationSchema.default('linear'),
  })
  .strict();

const surface = {
  color: UnitColorSchema,
  metallic: fraction.default(0),
  opacity: fraction.optional(),
  ior: z.number().min(1).max(4).optional(),
  transmission: fraction.optional(),
  emission: z
    .object({ color: UnitColorSchema, strength: z.number().min(0).max(1000) })
    .strict()
    .optional(),
  textures: z
    .object({
      color: TextureSchema.optional(),
      roughness: TextureSchema.optional(),
      metallic: TextureSchema.optional(),
      opacity: TextureSchema.optional(),
    })
    .strict()
    .optional(),
  procedural: z
    .object({
      kind: z.enum(['noise', 'checker']),
      scale: z.number().positive().max(1000),
      color: UnitColorSchema,
    })
    .strict()
    .optional(),
  fresnelFade: z
    .object({
      power: z.number().min(0.1).max(16).default(2),
      blend: fraction.default(0.5),
    })
    .strict()
    .optional(),
};

export const MaterialSchema = z
  .object({
    id: StableIdSchema,
    ...surface,
    roughness: fraction.default(0.65),
    colorKeys: z.array(MaterialColorKeySchema).min(1).max(1024).optional(),
    opacityKeys: z.array(MaterialOpacityKeySchema).min(1).max(1024).optional(),
    emissionKeys: z
      .array(MaterialEmissionKeySchema)
      .min(1)
      .max(1024)
      .optional(),
  })
  .strict()
  .superRefine((material, context) => {
    for (const [field, keys] of [
      ['colorKeys', material.colorKeys],
      ['opacityKeys', material.opacityKeys],
      ['emissionKeys', material.emissionKeys],
    ] as const) {
      if (!keys) continue;
      for (let i = 1; i < keys.length; i += 1) {
        if (keys[i]!.frame <= keys[i - 1]!.frame) {
          context.addIssue({
            code: 'custom',
            path: [field, i, 'frame'],
            message:
              'Material animation keyframes must be in strictly increasing frame order',
          });
        }
      }
    }
  });

export const CharacterMaterialSchema = z
  .object({
    ...surface,
    roughness: fraction.default(0.72),
  })
  .strict();
