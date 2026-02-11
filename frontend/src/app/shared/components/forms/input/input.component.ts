// last update: 2026-01

import { CommonModule } from '@angular/common';
import {
	Component,
	EventEmitter,
	Injector,
	Input,
	OnInit,
	Output,
	forwardRef
} from '@angular/core';
import {
	AbstractControl,
	ControlValueAccessor,
	FormsModule,
	NG_VALIDATORS,
	NG_VALUE_ACCESSOR,
	NgControl,
	ReactiveFormsModule,
	ValidationErrors,
	Validator,
} from '@angular/forms';
import { InputTextModule } from 'primeng/inputtext';
import { FloatLabel } from 'primeng/floatlabel';
import { LoaderComponent } from "../../loader/loader.component";
import { IconProp } from '@fortawesome/fontawesome-svg-core';
import { FaIconComponent } from "@fortawesome/angular-fontawesome";

@Component({
	selector: 'app-input',
	standalone: true,
	imports: [
		CommonModule,
		FormsModule,
		ReactiveFormsModule,
		InputTextModule,
		FloatLabel,
		LoaderComponent,
		FaIconComponent
	],
	templateUrl: './input.component.html',
	styleUrl: './input.component.scss',
	providers: [
		{
			provide: NG_VALUE_ACCESSOR,
			useExisting: forwardRef(() => InputComponent),
			multi: true,
		},
		{
			provide: NG_VALIDATORS,
			useExisting: InputComponent,
			multi: true,
		},
	],
})
export class InputComponent implements ControlValueAccessor, Validator, OnInit {
	@Input() type: "text" | "password" | "disabled" | "number" | "email" | "color" | "hidden" | "date" | "datetime-local" = "text";
	@Input() label: string = "";
	@Input() translate: string = "";
	@Input() placeholder: string = "";
	@Input() id: string = "";
	@Input() required: boolean = false;
	@Input() autocomplete: string = "";
	@Input() extraClass: string = "";
	@Input() loading: boolean = false;
	@Input() preIcon: IconProp | null = null;

	@Input() value?: any;
	@Output() valueChange: EventEmitter<string> = new EventEmitter<string>();
	@Output() keyUp: EventEmitter<string> = new EventEmitter<string>();

	@Input() error: boolean = false;

	public floatPos: "in" | "over" | "on" = "on";

	constructor(private injector: Injector) { }
	ngOnInit(): void {
		if (!this.id) {
			const ngControl: NgControl | null = this.injector.get(NgControl, null);
			this.id = ngControl?.name?.toString() || "invalid_id";
		}
		if (!this.autocomplete) this.autocomplete = this.id;
	}

	public valueEmit(): void {
		this.valueChange.emit(this.value);
		this.onChange(this.value);
	}

	public onKeyup(event: KeyboardEvent): void {
		this.keyUp.emit((event.target as HTMLInputElement).value);
	}

	writeValue(delta: any): void {
		this.value = delta;
	}

	onChange = (delta: any) => { };
	onTouched = () => {
	};
	registerOnChange(fn: (v: any) => void): void {
		this.onChange = fn;
	}
	registerOnTouched(fn: () => void): void {
		this.onTouched = fn;
	}

	validate(control: AbstractControl): ValidationErrors | null {
		if (!this.required) return null;
		if (!control.value) {
			this.error = true;
			return { required: true };
		}
		this.error = false;
		return null;
	}
}
