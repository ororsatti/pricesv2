import type { HTMLProps } from 'react'

export type InputProps = {
    value: string
    setValue(v: string): void
} & HTMLProps<HTMLInputElement>

export const Input = ({ value, setValue, ...rest }: InputProps) => {
    return (
        <input
            className="input-component__input "
            value={value}
            onChange={(e) => setValue(e.target.value)}
            {...rest}
        />
    )
}
