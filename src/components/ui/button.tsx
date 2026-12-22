import { Slot } from '@radix-ui/react-slot'
import { cva, type VariantProps } from 'class-variance-authority'
import type { ComponentProps } from 'react'
import { cn } from '@/lib/utils'

const buttonVariants = cva(
  'label-caps inline-flex min-h-11 cursor-pointer items-center justify-center whitespace-nowrap transition-[background-color,color,transform] duration-200 active:scale-95 motion-reduce:transform-none disabled:pointer-events-none disabled:opacity-50',
  {
    variants: {
      variant: {
        outline: 'border border-plum/45 bg-white/25 px-8 text-plum shadow-[inset_0_0_0_3px_var(--color-page),inset_0_0_0_4px_rgb(90_74_92/0.18)] hover:bg-plum hover:text-white',
        pill: 'rounded-full bg-white/80 px-5 text-plum-deep hover:bg-white',
      },
    },
    defaultVariants: { variant: 'outline' },
  },
)

interface ButtonProps extends ComponentProps<'button'>, VariantProps<typeof buttonVariants> {
  asChild?: boolean
}

export function Button({ className, variant, asChild = false, ...props }: ButtonProps) {
  const Comp = asChild ? Slot : 'button'
  return <Comp className={cn(buttonVariants({ variant }), className)} {...props} />
}
