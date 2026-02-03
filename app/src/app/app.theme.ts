import { definePreset } from '@primeuix/themes';
import Material from '@primeuix/themes/material';
import { ButtonTokenSections } from '@primeuix/themes/types/button';

const colors = {
	primary: {
		background: 'var(--primary)',
		color: 'var(--primary-contrast-color)',
	},
	secondary: {
		background: 'var(--secondary)',
		color: 'var(--secondary-contrast-color)',
	}
}

const panelColors = {
	background: 'var(--surface-card)',
	color: 'var(--text-color)',
	border: '1px solid var(--surface-border)',
};

const inputColors = {
	background: 'var(--surface-card)',
	borderColor: 'var(--surface-border)',
	color: 'var(--text-color)',
	placeholderColor: 'var(--text-color-secondary)',
	hover: {
		borderColor: 'var(--primary)'
	},
	focus: {
		borderColor: 'var(--primary)',
		shadow: '0 0 0 1px var(--primary)'
	}
};

const buttonColors: ButtonTokenSections.Root = {
	primary: {
		...colors.primary,
		hoverBackground: 'var(--primary-hover-color)',
		hoverColor: 'var(--primary-contrast-color)',
	},
	secondary: {
		...colors.secondary,
	},
	success: {
		color: '#FFF',
	}
};


export const EvexiaTheme = definePreset(Material, {
	semantic: {
		primary: {
			50: 'var(--primary)',
			100: 'var(--primary)',
			200: 'var(--primary)',
			300: 'var(--primary)',
			400: 'var(--primary)',
			500: 'var(--primary)',
			600: 'var(--primary)',
			700: 'var(--primary)',
			800: 'var(--primary)',
			900: 'var(--primary)',
			950: 'var(--primary)',
		},
		focus: {
			shadow: '0 0 0 2px var(--surface-card), 0 0 0 4px var(--primary), 0 1px 2px 0 black'
		},
	},
	components: {
		button: {
			colorScheme: {
				light: { root: buttonColors },
				dark: {
					root: buttonColors,
					text: {
						secondary: {
							hoverBackground: 'var(--surface-border)',
							color: 'var(--text-color)',
						},
					},
				},
			},
			root: {
				paddingX: "0.2rem",
				paddingY: "0.5rem",
			},
		},
		card: {
			root: {
				...panelColors,
				borderRadius: "10px",
			},
			body: {
				padding: "0",
			}
		},
		datatable: {
			header: panelColors,
			headerCell: panelColors,
			row: panelColors,
			bodyCell: {
				borderColor: "var(--surface-border)",
			},
			footer: panelColors,
		},
		dialog: {
			root: panelColors,
		},
		dropdown: {
			root: {
				borderColor: 'var(--surface-border)',
				color: 'var(--text-color)'
			},
			list: {
				background: 'var(--surface-card)',
				borderColor: 'var(--surface-border)',
				color: 'var(--text-color)',
			},
			item: {
				color: 'var(--text-color)',
				hover: {
					background: 'var(--surface-hover)',
					color: 'var(--text-color)',
				},
				selected: {
					background: 'var(--primary)',
					color: 'var(--primary-contrast-color)',
				}
			}
		},
		fileupload: {
			root: {
				...inputColors,
			},
		},
		floatlabel: {
			on: {
				active: {
					background: panelColors.background,
				},
			},
			root: {
                
			}
		},
		input: inputColors,
		inputtext: {
			root: {
				...inputColors,
				disabledBackground: 'var(--secondary)',
				disabledColor: 'var(--primary-contrast-color)',
			},
		},
		menu: {
			root: panelColors,
			item: {
				color: 'var(--menu-font-color)',
				focusBackground: 'var(--menu-hover-color)',
				icon: {
					color: 'var(--menu-font-color)',
					focusColor: 'var(--menu-hover-color)',
				}
			}
		},
		panel: {
			root: {
				...panelColors,
				borderRadius: '10px',
				borderColor: 'var(--surface-border)',
			},
			header: {
				...panelColors,
				borderRadius: '10px',
				borderColor: 'var(--surface-border)',
			},
		},
		paginator: {
			root: panelColors,
		},
		select: {
			root: {
				...inputColors,
				disabledBackground: 'var(--surface)',
				disabledColor: 'var(--primary)',
				placeholderColor: 'var(--primary)',
			},
			option: {
				...inputColors,
				selectedBackground: 'var(--surface-hover)',
				selectedColor: 'var(--primary)',
				selectedFocusBackground: 'var(--surface-hover)',
				selectedFocusColor: 'var(--primary)',
			},
			optionGroup: inputColors,
			overlay: inputColors,
		},
		sidebar: {
			root: panelColors,
		},
		stepper: {
			steppanel: panelColors,
			stepNumber: {
				background: 'var(--background-color)',
				borderColor: 'var(--surface-border)',
				activeBorderColor: 'var(--primary)',
				activeBackground: 'var(--background-color)',
			},
			stepTitle: {
				color: 'var(--surface-detail)',
				activeColor: 'var(--primary)',
			},
		},
		table: {
			root: panelColors,
			header: {
				background: 'var(--surface-card)',
				borderColor: 'var(--surface-border)',
				color: 'var(--text-color)',
			},
			headerCell: {
				background: 'var(--surface-card)',
				borderColor: 'var(--surface-border)',
				color: 'var(--text-color)',
			},
			bodyCell: {
				background: 'var(--surface-card)',
				borderColor: 'var(--surface-border)',
				color: 'var(--text-color)',
			},
			row: {
				background: 'var(--surface-card)',
				color: 'var(--text-color)',
				hover: {
					background: 'var(--surface-hover)',
					color: 'var(--text-color)',
				}
			}
		},
		textarea: {
			root: inputColors,
		},
	},
});

// console.log("theme", EvexiaTheme.components?.button );
