import { Input } from '../../../components/Input/Input'
import type { Nullable } from '../../../types/types'
import { isEmpty, isNil } from '../../../utils/utils'
import './SearchInput.less'

type Suggestion = {
    label: string
    value: string

    description?: string
    imgUrl?: string
}

type SearchInputProps = {
    searchTerm: string
    setSearchTerm(value: string): void
    placeholder?: string

    suggestions?: Suggestion[]
    loadingSuggestions?: boolean
    suggestionsError?: Nullable<Error>
}

export const SearchInput = ({
    searchTerm,
    setSearchTerm,
    suggestions = [],
    placeholder = '',
    loadingSuggestions = false,
    suggestionsError = null,
}: SearchInputProps) => {
    return (
        <div className="search-input__container">
            <Input
                style={{ width: 450 }}
                value={searchTerm}
                setValue={setSearchTerm}
                placeholder={placeholder}
            />
            {!isEmpty(searchTerm) && (
                <div className="search-input__suggestions-container">
                    <ul>
                        {loadingSuggestions && <li>Loading... </li>}
                        {!isNil(suggestionsError) && (
                            <li className="suggestion__container suggestion__container--error">
                                {suggestionsError?.message ?? 'טעינה נכשלה'}
                            </li>
                        )}

                        {!isEmpty(suggestions) &&
                            suggestions.map((suggestion) => (
                                <SearchInputOption suggestion={suggestion} />
                            ))}
                    </ul>
                </div>
            )}
        </div>
    )
}

type SearchInputOptionProps = {
    suggestion: Suggestion
    onClick?(): void
}

const SearchInputOption = ({ suggestion, onClick }: SearchInputOptionProps) => {
    return (
        <li className="suggestion__container" onClick={onClick}>
            <div className="suggestion__image-container">
                {isEmpty(suggestion.imgUrl) && (
                    <div
                        style={{
                            width: '100%',
                            height: '100%',
                            background: 'red',
                        }}
                    />
                )}
                {!isEmpty(suggestion.imgUrl) && (
                    <img src={suggestion!.imgUrl} />
                )}
            </div>
            <div className="suggestion__text-container">
                <span className="suggestion__title">{suggestion.label}</span>
                <span className="suggestion__description">
                    {suggestion.description ?? 'אין תיאור'}
                </span>
            </div>
        </li>
    )
}
